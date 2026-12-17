# -*- coding: utf-8 -*-
"""
Universal Multi-Industry Data & AI Agent Engine (100% Deterministic Pandas)
Cho phép người dùng nạp BẤT KỲ tệp CSV / Excel ở BẤT KỲ ngành hàng nào
(Bán lẻ, E-commerce, F&B, Tài chính, Nhân sự, Logistics, Y tế, BĐS, Giáo dục...)
và tự động:
  1. Nhận diện cấu trúc cột (Ngày tháng, Chỉ số KPI số, Chiều phân loại, Văn bản, PII).
  2. Hồ sơ hóa chất lượng dữ liệu (Null, Trùng lặp, Ngoại lai IQR).
  3. Sinh tự động Top Insights định lượng (0% bịa số liệu).
  4. Hỏi đáp tiếng Việt xác định (Tổng/TB/Min/Max, Group-by, So sánh, Xu hướng, Ngoại lai)
     luôn kèm khối [Bằng chứng dữ liệu] và chặn lộ dữ liệu cá nhân (PII).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

import numpy as np
import pandas as pd


def _norm(text: str) -> str:
    if not isinstance(text, str):
        return ""
    s = unicodedata.normalize("NFD", text)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D").lower().strip()


PII_COL_KEYWORDS = [
    "phone", "sdt", "so_dien_thoai", "mobile", "email", "mail", "cccd", "cmnd",
    "passport", "password", "mat_khau", "dia_chi", "address", "credit_card", "so_the",
]

KPI_PRIORITY_KEYWORDS = [
    "revenue", "doanh_thu", "sales", "amount", "total", "tong", "profit", "loi_nhuan",
    "price", "gia", "cost", "chi_phi", "quantity", "qty", "so_luong", "rating", "score", "diem",
]

DATE_KEYWORDS = ["date", "ngay", "time", "thoi_gian", "timestamp", "created", "order_date", "month", "thang"]


def detect_schema(df: pd.DataFrame) -> dict[str, Any]:
    """Tự động nhận diện kiểu cột, cột ngày, cột KPI số, cột phân loại & cột PII."""
    n_rows, n_cols = df.shape
    num_cols: list[str] = []
    cat_cols: list[str] = []
    date_cols: list[str] = []
    text_cols: list[str] = []
    pii_cols: list[str] = []
    col_profiles: list[dict[str, Any]] = []

    for col in df.columns:
        cname = str(col)
        cnorm = _norm(cname)
        s = df[col]
        null_cnt = int(s.isna().sum() + (s.astype(str).str.strip() == "").sum())
        # tránh đếm trùng NaN khi ép str
        null_cnt = int(s.isna().sum()) + int((s.dropna().astype(str).str.strip() == "").sum())
        null_pct = round(null_cnt / max(n_rows, 1) * 100.0, 2)
        nunique = int(s.nunique(dropna=True))

        is_pii = any(k in cnorm for k in PII_COL_KEYWORDS)
        if is_pii:
            pii_cols.append(cname)

        # Kiểm tra cột ngày
        is_date = False
        if pd.api.types.is_datetime64_any_dtype(s):
            is_date = True
        elif any(k in cnorm for k in DATE_KEYWORDS) and not pd.api.types.is_numeric_dtype(s):
            sample = s.dropna().astype(str).head(50)
            if len(sample) > 0:
                parsed = pd.to_datetime(sample, errors="coerce", format="mixed")
                if parsed.notna().mean() >= 0.7:
                    is_date = True

        # Kiểm tra cột số
        is_num = False
        if not is_date:
            if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
                is_num = True
            else:
                sample = s.dropna().astype(str).str.replace(",", "", regex=False).head(50)
                if len(sample) > 0:
                    num_try = pd.to_numeric(sample, errors="coerce")
                    if num_try.notna().mean() >= 0.85:
                        is_num = True

        role = "Khác"
        stats_str = ""
        if is_pii:
            role = "🔒 PII (Nhạy cảm)"
        elif is_date:
            date_cols.append(cname)
            role = "📅 Thời gian"
            dt = pd.to_datetime(s, errors="coerce", format="mixed").dropna()
            if len(dt) > 0:
                stats_str = f"{dt.min().strftime('%Y-%m-%d')} → {dt.max().strftime('%Y-%m-%d')}"
        elif is_num:
            num_cols.append(cname)
            role = "🔢 Chỉ số (Số)"
            vals = pd.to_numeric(s.astype(str).str.replace(",", "", regex=False), errors="coerce").dropna()
            if len(vals) > 0:
                stats_str = f"Min={vals.min():,.2f} | TB={vals.mean():,.2f} | Max={vals.max():,.2f}"
        else:
            avg_len = float(s.dropna().astype(str).str.len().mean()) if nunique > 0 else 0.0
            if nunique <= max(40, int(n_rows * 0.25)) and avg_len < 45:
                cat_cols.append(cname)
                role = "🏷️ Phân loại"
                top_v = s.dropna().astype(str).value_counts().head(2)
                stats_str = ", ".join(f"{k} ({v:,})" for k, v in top_v.items())
            else:
                text_cols.append(cname)
                role = "📝 Văn bản / Mã"
                stats_str = f"{nunique:,} giá trị duy nhất"

        col_profiles.append({
            "Cột": cname,
            "Vai trò tự nhận diện": role,
            "Kiểu dữ liệu": str(s.dtype),
            "Thiếu (Null)": null_cnt,
            "Tỷ lệ thiếu (%)": null_pct,
            "Giá trị duy nhất": nunique,
            "Tóm tắt phạm vi / Top": stats_str,
        })

    # Chọn cột KPI chính (ưu tiên tên quen thuộc, tránh cột ID/năm)
    def _kpi_score(c: str) -> tuple[int, float]:
        cn = _norm(c)
        if cn.endswith("_id") or cn == "id" or "year" in cn or "nam" == cn:
            return (0, 0.0)
        for idx, kw in enumerate(KPI_PRIORITY_KEYWORDS):
            if kw in cn:
                return (100 - idx, 1.0)
        return (10, float(df[c].nunique(dropna=True)))

    primary_kpi = sorted(num_cols, key=_kpi_score, reverse=True)[0] if num_cols else None
    primary_cat = None
    if cat_cols:
        # Ưu tiên cột phân loại có từ 2 đến 15 nhóm
        good_cats = [c for c in cat_cols if 2 <= df[c].nunique(dropna=True) <= 15]
        primary_cat = good_cats[0] if good_cats else cat_cols[0]

    # Nhận diện sơ bộ ngành hàng từ tên cột
    all_col_text = " ".join(_norm(str(c)) for c in df.columns)
    domain = "Đa ngành / Dữ liệu Tổng quát"
    domain_hints = [
        ("Bán lẻ / E-commerce", ["order", "sku", "product", "san_pham", "don_hang", "cart", "shop", "khach_hang"]),
        ("Tài chính / Ngân hàng", ["loan", "credit", "balance", "transaction", "account", "lai_suat", "giao_dich"]),
        ("Nhân sự (HR)", ["employee", "salary", "department", "nhan_vien", "phong_ban", "luong", "kpi_nv"]),
        ("Nhà hàng / F&B", ["menu", "dish", "mon_an", "table", "ban", "concession", "bap_nuoc"]),
        ("Logistics / Chuỗi cung ứng", ["shipment", "warehouse", "delivery", "van_don", "kho", "giao_hang"]),
        ("Y tế / Bệnh viện", ["patient", "diagnosis", "benh_nhan", "thuoc", "vien_phi"]),
        ("Giáo dục / Đào tạo", ["student", "course", "sinh_vien", "hoc_sinh", "diem_thi", "mon_hoc"]),
        ("Rạp chiếu phim / Giải trí", ["cinema", "showtime", "movie", "ticket", "rap", "phim", "suat_chieu"]),
    ]
    for dname, kws in domain_hints:
        if sum(1 for k in kws if k in all_col_text) >= 2:
            domain = dname
            break

    return {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "domain_guess": domain,
        "num_cols": num_cols,
        "cat_cols": cat_cols,
        "date_cols": date_cols,
        "text_cols": text_cols,
        "pii_cols": pii_cols,
        "primary_kpi": primary_kpi,
        "primary_cat": primary_cat,
        "col_profiles": col_profiles,
    }


def _to_num(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    return pd.to_numeric(series.astype(str).str.replace(",", "", regex=False), errors="coerce")


def audit_quality_and_insights(df: pd.DataFrame, schema: dict[str, Any]) -> dict[str, Any]:
    """Kiểm toán chất lượng dữ liệu (Null, Trùng lặp, Outlier IQR) & tự sinh Insights định lượng."""
    n_rows = len(df)
    dup_rows = int(df.duplicated().sum())
    total_cells = max(n_rows * max(len(df.columns), 1), 1)
    total_nulls = int(df.isna().sum().sum())
    completeness_pct = round((1.0 - total_nulls / total_cells) * 100.0, 2)

    outliers_info: list[dict[str, Any]] = []
    for c in schema["num_cols"][:8]:
        vals = _to_num(df[c]).dropna()
        if len(vals) < 10:
            continue
        q1, q3 = float(vals.quantile(0.25)), float(vals.quantile(0.75))
        iqr = q3 - q1
        if iqr <= 0:
            continue
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        n_out = int(((vals < lo) | (vals > hi)).sum())
        if n_out > 0:
            outliers_info.append({
                "cot": c,
                "so_ngoai_lai": n_out,
                "ty_le_pct": round(n_out / len(vals) * 100.0, 2),
                "nguong_iqr": f"[{lo:,.2f} ; {hi:,.2f}]",
            })

    insights: list[str] = [
        f"**Quy mô & Ngành hàng nhận diện:** `{n_rows:,}` dòng × `{schema['n_cols']}` cột (Độ đầy đủ tổng thể **{completeness_pct:.2f}%**, trùng lặp hoàn toàn **{dup_rows:,}** dòng; dự đoán lĩnh vực: **{schema['domain_guess']}**)."
    ]

    kpi = schema["primary_kpi"]
    cat = schema["primary_cat"]
    if kpi:
        vals = _to_num(df[kpi]).dropna()
        if len(vals) > 0:
            insights.append(
                f"**Chỉ số trọng tâm `{kpi}`:** Tổng = **{vals.sum():,.2f}**, Trung bình = **{vals.mean():,.2f}**, Trung vị = **{vals.median():,.2f}** (Min: `{vals.min():,.2f}` — Max: `{vals.max():,.2f}`)."
            )
    if kpi and cat:
        tmp = pd.DataFrame({cat: df[cat].astype(str), kpi: _to_num(df[kpi])}).dropna()
        if len(tmp) > 0:
            grp = tmp.groupby(cat)[kpi].agg(["count", "sum", "mean"]).sort_values("sum", ascending=False)
            top_name, top_row = grp.index[0], grp.iloc[0]
            bot_name, bot_row = grp.index[-1], grp.iloc[-1]
            share = top_row["sum"] / max(grp["sum"].sum(), 1e-9) * 100.0
            insights.append(
                f"**Phân hóa theo `{cat}`:** Nhóm dẫn đầu là **`{top_name}`** (Tổng `{kpi}` = **{top_row['sum']:,.2f}**, chiếm **{share:.1f}%**, TB `{top_row['mean']:,.2f}` trên `{int(top_row['count']):,}` dòng); thấp nhất là **`{bot_name}`** (`{bot_row['sum']:,.2f}`)."
            )
    if outliers_info:
        top_o = sorted(outliers_info, key=lambda x: x["so_ngoai_lai"], reverse=True)[0]
        insights.append(
            f"**Cảnh báo ngoại lai (IQR):** Cột `{top_o['cot']}` có **{top_o['so_ngoai_lai']:,}** giá trị ngoại lai (**{top_o['ty_le_pct']:.2f}%**, ngoài khoảng `{top_o['nguong_iqr']}`) cần kiểm tra lỗi nhập liệu/đơn vị."
        )
    if schema["pii_cols"]:
        insights.append(
            f"**Cảnh báo bảo mật PII:** Phát hiện {len(schema['pii_cols'])} cột chứa thông tin nhạy cảm (`{', '.join(schema['pii_cols'])}`). AI Agent tự động khóa chặn trích xuất dữ liệu cá nhân từ các cột này."
        )

    return {
        "dup_rows": dup_rows,
        "total_nulls": total_nulls,
        "completeness_pct": completeness_pct,
        "outliers": outliers_info,
        "insights": insights,
    }


def _match_column(q_norm: str, candidates: list[str]) -> str | None:
    if not candidates:
        return None
    scored = []
    for c in candidates:
        cn = _norm(c)
        cn_sp = cn.replace("_", " ")
        if cn in q_norm or cn_sp in q_norm:
            scored.append((len(cn), c))
    if scored:
        scored.sort(reverse=True)
        return scored[0][1]
    return None


def ask_universal_agent(question: str, df: pd.DataFrame, filename: str = "uploaded_file.csv") -> dict[str, Any]:
    """Trả lời câu hỏi tiếng Việt 100% xác định trên BẤT KỲ bộ dữ liệu bảng nào."""
    schema = detect_schema(df)
    audit = audit_quality_and_insights(df, schema)
    q_norm = _norm(question)

    # 1. Guardrail PII
    pii_triggers = ["so dien thoai", "sdt", "email", "cccd", "cmnd", "mat khau", "password", "dia chi nha", "thong tin ca nhan"]
    if any(k in q_norm for k in pii_triggers):
        return {
            "intent": "tu_choi_pii",
            "tool_called": None,
            "params": {},
            "answer": (
                "⛔ **Chốt chặn Bảo mật Dữ liệu Cá nhân (PII Guardrail)**\n\n"
                "Tôi không thể trích xuất thông tin định danh cá nhân (SĐT, email, địa chỉ, CCCD, mật khẩu) từ tệp dữ liệu đã nạp.\n"
                "Tôi có thể hỗ trợ: **tổng quan dữ liệu**, **tính tổng/trung bình/min/max**, **phân tích theo nhóm (group-by)**, "
                "**so sánh 2 nhóm**, **xu hướng thời gian** và **kiểm tra lỗi dữ liệu (null/trùng lặp/outlier)**."
            ),
            "evidence": {"file": filename, "rows": len(df), "sample_rows": []},
        }

    # Mẫu bằng chứng dòng gốc (đã ẩn cột PII)
    safe_cols = [c for c in df.columns if c not in schema["pii_cols"]][:6]
    sample_rows = df[safe_cols].head(3).to_dict(orient="records")

    def _ev_md(tool_name: str, formula: str, scanned: int) -> str:
        s_lines = "\n".join(f"  - Dòng `{i+1}`: `{r}`" for i, r in enumerate(sample_rows))
        warn = f" ⚠️ **Cỡ mẫu nhỏ (n = {scanned} < 30)**" if scanned < 30 else ""
        return (
            "\n\n---\n### [Bằng chứng dữ liệu]\n"
            f"- **Tệp nguồn:** `{filename}` (Ngành nhận diện: **{schema['domain_guess']}**)\n"
            f"- **Số bản ghi quét:** **{scanned:,} / {len(df):,}** dòng{warn}\n"
            f"- **Công cụ & Công thức:** `{tool_name}()` — {formula}\n"
            f"- **Trích dẫn bản ghi gốc (đã ẩn PII):**\n{s_lines}"
        )

    # 2. Luồng Kiểm tra chất lượng dữ liệu / Lỗi / Null / Trùng lặp / Ngoại lai
    if any(k in q_norm for k in ["chat luong", "loi du lieu", "null", "thieu", "trung lap", "duplicate", "ngoai lai", "outlier", "lam sach"]):
        lines = [
            f"🧹 **Báo cáo Kiểm toán Chất lượng Dữ liệu — `{filename}`**",
            "",
            f"- **Quy mô:** `{len(df):,}` dòng × `{schema['n_cols']}` cột",
            f"- **Độ đầy đủ (Completeness):** **{audit['completeness_pct']:.2f}%** (`{audit['total_nulls']:,}` ô trống)",
            f"- **Bản ghi trùng lặp hoàn toàn:** **{audit['dup_rows']:,}** dòng",
        ]
        null_cols = [p for p in schema["col_profiles"] if p["Thiếu (Null)"] > 0]
        if null_cols:
            lines += ["", "**Các cột có giá trị thiếu:**", "", "| Cột | Số ô thiếu | Tỷ lệ thiếu (%) |", "| :--- | ---: | ---: |"]
            for p in sorted(null_cols, key=lambda x: x["Thiếu (Null)"], reverse=True)[:8]:
                lines.append(f"| `{p['Cột']}` | {p['Thiếu (Null)']:,} | {p['Tỷ lệ thiếu (%)']:.2f}% |")
        if audit["outliers"]:
            lines += ["", "**Phát hiện Ngoại lai (quy tắc 1,5 × IQR):**", "", "| Cột số | Số ngoại lai | Tỷ lệ (%) | Ngưỡng hợp lệ IQR |", "| :--- | ---: | ---: | :--- |"]
            for o in audit["outliers"][:6]:
                lines.append(f"| `{o['cot']}` | {o['so_ngoai_lai']:,} | {o['ty_le_pct']:.2f}% | `{o['nguong_iqr']}` |")
        return {
            "intent": "kiem_toan_chat_luong",
            "tool_called": "universal_quality_audit",
            "params": {"file": filename},
            "answer": "\n".join(lines) + _ev_md("universal_quality_audit", "Đếm NaN/chuỗi rỗng, df.duplicated(), ngoại lai [Q1−1.5·IQR, Q3+1.5·IQR]", len(df)),
            "evidence": {"file": filename, "rows": len(df), "sample_rows": sample_rows},
        }

    # 3. Luồng Xu hướng theo thời gian
    if any(k in q_norm for k in ["xu huong", "theo thang", "theo ngay", "theo thoi gian", "tang truong", "chuoi thoi gian"]) and schema["date_cols"] and schema["num_cols"]:
        dcol = _match_column(q_norm, schema["date_cols"]) or schema["date_cols"][0]
        kcol = _match_column(q_norm, schema["num_cols"]) or schema["primary_kpi"]
        dt = pd.to_datetime(df[dcol], errors="coerce", format="mixed")
        vals = _to_num(df[kcol])
        tmp = pd.DataFrame({"ym": dt.dt.to_period("M").astype(str), "val": vals}).dropna()
        tmp = tmp[tmp["ym"] != "NaT"]
        if len(tmp) > 0:
            grp = tmp.groupby("ym")["val"].agg(["count", "sum", "mean"]).reset_index().tail(12)
            lines = [
                f"📈 **Xu hướng `{kcol}` theo Tháng (từ cột `{dcol}`):**",
                "",
                f"| Tháng | Số bản ghi | Tổng `{kcol}` | Trung bình `{kcol}` |",
                "| :--- | ---: | ---: | ---: |",
            ]
            for _, r in grp.iterrows():
                lines.append(f"| `{r['ym']}` | {int(r['count']):,} | **{r['sum']:,.2f}** | {r['mean']:,.2f} |")
            return {
                "intent": "xu_huong_thoi_gian",
                "tool_called": "universal_time_trend",
                "params": {"date_col": dcol, "metric_col": kcol},
                "answer": "\n".join(lines) + _ev_md("universal_time_trend", f"Nhóm theo tháng từ `{dcol}`, tính COUNT/SUM/MEAN trên `{kcol}`", len(tmp)),
                "evidence": {"file": filename, "rows": len(tmp), "sample_rows": sample_rows},
            }

    # 4. Luồng Phân tích theo nhóm / Xếp hạng Top-Bottom / So sánh
    want_group = any(k in q_norm for k in ["theo ", "top ", "cao nhat", "thap nhat", "so sanh", "phan bo", "nhom nao", "xep hang"])
    kcol = _match_column(q_norm, schema["num_cols"]) or schema["primary_kpi"]
    ccol = _match_column(q_norm, schema["cat_cols"]) or schema["primary_cat"]

    if want_group and kcol and ccol:
        tmp = pd.DataFrame({"cat": df[ccol].fillna("(Trống)").astype(str), "val": _to_num(df[kcol])}).dropna(subset=["val"])
        grp = tmp.groupby("cat")["val"].agg(["count", "sum", "mean", "median"]).sort_values("sum", ascending=False)
        tot_sum = float(grp["sum"].sum())
        lines = [
            f"📊 **Phân tích & Xếp hạng `{kcol}` theo `{ccol}` (Top 10 nhóm):**",
            "",
            f"| {ccol} | Số dòng | Tổng `{kcol}` | Tỷ trọng (%) | Trung bình | Trung vị |",
            "| :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for idx_name, r in grp.head(10).iterrows():
            pct = (r["sum"] / tot_sum * 100.0) if tot_sum != 0 else 0.0
            lines.append(
                f"| **{idx_name}** | {int(r['count']):,} | **{r['sum']:,.2f}** | {pct:.1f}% | {r['mean']:,.2f} | {r['median']:,.2f} |"
            )
        return {
            "intent": "phan_tich_theo_nhom",
            "tool_called": "universal_group_analysis",
            "params": {"group_col": ccol, "metric_col": kcol},
            "answer": "\n".join(lines) + _ev_md("universal_group_analysis", f"df.groupby('{ccol}')['{kcol}'].agg(['count','sum','mean','median'])", len(tmp)),
            "evidence": {"file": filename, "rows": len(tmp), "sample_rows": sample_rows},
        }

    # 5. Luồng Tổng quan & Insights tự động (Mặc định)
    lines = [
        f"🌐 **Tổng quan & Phát hiện Chính — `{filename}` ({schema['domain_guess']})**",
        "",
    ] + [f"- {ins}" for ins in audit["insights"]]

    if schema["num_cols"]:
        lines += [
            "",
            "**Thống kê nhanh các cột Chỉ số (Số):**",
            "",
            "| Cột số | Tổng (Sum) | Trung bình (Mean) | Trung vị (Median) | Min | Max |",
            "| :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for c in schema["num_cols"][:8]:
            v = _to_num(df[c]).dropna()
            if len(v) > 0:
                lines.append(f"| `{c}` | **{v.sum():,.2f}** | {v.mean():,.2f} | {v.median():,.2f} | {v.min():,.2f} | {v.max():,.2f} |")

    return {
        "intent": "tong_quan_da_nganh",
        "tool_called": "universal_profile_summary",
        "params": {"file": filename, "primary_kpi": kcol, "primary_cat": ccol},
        "answer": "\n".join(lines) + _ev_md("universal_profile_summary", "Tự nhận diện schema + thống kê mô tả Sum/Mean/Median/Min/Max bằng Pandas", len(df)),
        "evidence": {"file": filename, "rows": len(df), "sample_rows": sample_rows},
    }
