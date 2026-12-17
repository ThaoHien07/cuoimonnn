# -*- coding: utf-8 -*-
"""
Tầng 1 – Công cụ Tra cứu & Tính toán Xác định (Deterministic Data Tools)
Dự án: GALAXY CINEMA OPS-DA AGENT (Hồ sơ GLX-OPS-DA-08 — Hạng mục G)

Nguyên tắc cốt lõi:
- 100% chỉ đọc (Read-Only) trên dữ liệu sạch Hạng mục C, D, E.
- Không chạm vào dữ liệu cá nhân thành viên (members.csv).
- Mọi phép tính (tổng, trung bình, tỷ lệ lấp đầy có trọng số, tăng trưởng %)
  đều thực thi bằng Pandas trên dữ liệu thật và trả về bằng chứng truy vết gốc.
"""

from __future__ import annotations

import os
import re
import unicodedata
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PATH_MART = os.path.join(BASE_DIR, "data_clean", "showtime_analytics_mart.csv")
PATH_FORECAST = os.path.join(BASE_DIR, "data_clean", "forecast_next_week.csv")
PATH_REVIEWS = os.path.join(BASE_DIR, "data_clean", "reviews_classified.csv")
PATH_MODEL_EVAL = os.path.join(BASE_DIR, "model_evaluation_q4_2025.csv")
PATH_CHANNEL_SPP = os.path.join(BASE_DIR, "data_clean", "channel_spp_by_year.csv")
PATH_MILP_XLSX = os.path.join(BASE_DIR, "lich_chieu_de_xuat_1_tuan.xlsx")
PATH_SPC_XLSX = os.path.join(BASE_DIR, "hang_muc_e_q7_q8_results.xlsx")
PATH_CINEMAS = os.path.join(BASE_DIR, "datasets", "cinemas.csv")

SLOT_LABEL_MAP = {
    "Sang": "Sáng (trước 12h)",
    "Trua": "Trưa (12h–15h)",
    "Chieu": "Chiều (15h–18h)",
    "Gio_vang": "Tối / Giờ vàng (18h–22h)",
    "Khuya": "Khuya (sau 22h)",
}


def strip_accents(text: str) -> str:
    if not isinstance(text, str):
        return ""
    s = unicodedata.normalize("NFD", text)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D").lower().strip()


@lru_cache(maxsize=1)
def load_cinemas() -> pd.DataFrame:
    df = pd.read_csv(PATH_CINEMAS)
    return df


@lru_cache(maxsize=1)
def get_cinema_map() -> dict[str, str]:
    df = load_cinemas()
    return dict(zip(df["cinema_id"], df["cinema_name"]))


@lru_cache(maxsize=1)
def load_mart() -> pd.DataFrame:
    df = pd.read_csv(PATH_MART, low_memory=False)
    df["show_date"] = df["show_date"].astype(str)
    # Gắn tên cụm rạp để tiện hiển thị
    cmap = get_cinema_map()
    df["ten_rap"] = df["rap_chieu"].map(cmap).fillna(df["rap_chieu"])
    # Phân tầng độ mạnh phim (nhất quán với Q4 Hạng mục E: Top 33% / Trung bình / Yếu theo vé bình quân)
    movie_avg = df.groupby("movie_id")["so_ve_ban"].mean()
    q33, q67 = movie_avg.quantile(1 / 3), movie_avg.quantile(2 / 3)

    def _strength(mid: Any) -> str:
        val = movie_avg.get(mid, 0.0)
        if val >= q67:
            return "Mạnh (Top 33%)"
        if val >= q33:
            return "Trung bình"
        return "Yếu (Bottom 33%)"

    strength_map = {mid: _strength(mid) for mid in movie_avg.index}
    df["do_manh_phim"] = df["movie_id"].map(strength_map)
    return df


@lru_cache(maxsize=1)
def load_forecast() -> pd.DataFrame:
    df = pd.read_csv(PATH_FORECAST, low_memory=False)
    df["show_date"] = df["show_date"].astype(str)
    cmap = get_cinema_map()
    df["ten_rap"] = df["rap_chieu"].map(cmap).fillna(df["rap_chieu"])
    return df


@lru_cache(maxsize=1)
def load_reviews() -> pd.DataFrame:
    df = pd.read_csv(PATH_REVIEWS, low_memory=False)
    df["review_date"] = df["review_date"].astype(str)
    cmap = get_cinema_map()
    df["ten_rap"] = df["cinema_id"].map(cmap).fillna(df["cinema_id"])
    return df


@lru_cache(maxsize=1)
def load_model_eval() -> dict[str, dict[str, Any]]:
    df = pd.read_csv(PATH_MODEL_EVAL)
    out: dict[str, dict[str, Any]] = {}
    for _, r in df.iterrows():
        out[str(r["segment"])] = {
            "shows_q4": int(r["shows_q4"]),
            "mae_occ_baseline_pct": round(float(r["mae_occ_baseline_pct"]), 3),
            "mae_occ_lgbm_pct": round(float(r["mae_occ_lgbm_pct"]), 3),
            "mae_tkt_lgbm": round(float(r["mae_tkt_lgbm"]), 2),
            "improvement_lgbm_pct": round(float(r["improvement_lgbm_pct"]), 2),
        }
    return out


@lru_cache(maxsize=1)
def load_channel_spp() -> pd.DataFrame:
    if os.path.exists(PATH_CHANNEL_SPP):
        return pd.read_csv(PATH_CHANNEL_SPP)
    return pd.DataFrame()


@lru_cache(maxsize=1)
def load_spc_alerts() -> pd.DataFrame:
    if os.path.exists(PATH_SPC_XLSX):
        return pd.read_excel(PATH_SPC_XLSX, sheet_name="3_Q7_CanhBao_SPC_BatThuong")
    return pd.DataFrame()


@lru_cache(maxsize=1)
def load_milp_summary() -> list[dict[str, Any]]:
    if os.path.exists(PATH_MILP_XLSX):
        df = pd.read_excel(PATH_MILP_XLSX, sheet_name="So_Sanh_De_Xuat_vs_Thuc_Te")
        return df.to_dict(orient="records")
    return []


def resolve_cinema_ids(values: list[str] | str | None) -> list[str] | None:
    if not values:
        return None
    if isinstance(values, str):
        values = [values]
    cmap = get_cinema_map()
    resolved: list[str] = []
    for raw in values:
        s = strip_accents(str(raw))
        m_code = re.search(r"\bc0?([1-9])\b", s)
        if m_code:
            cid = f"C0{m_code.group(1)}"
            if cid not in resolved:
                resolved.append(cid)
            continue
        for cid, cname in cmap.items():
            cn_norm = strip_accents(cname)
            short = cn_norm.replace("galaxy ", "")
            if s == cid.lower() or s in cn_norm or short in s:
                if cid not in resolved:
                    resolved.append(cid)
    return resolved if resolved else None


def resolve_time_slots(values: list[str] | str | None) -> list[str] | None:
    if not values:
        return None
    if isinstance(values, str):
        values = [values]
    mapping = {
        "sang": "Sang",
        "trua": "Trua",
        "chieu": "Chieu",
        "gio_vang": "Gio_vang",
        "gio vang": "Gio_vang",
        "toi": "Gio_vang",
        "khuya": "Khuya",
    }
    res: list[str] = []
    for v in values:
        nv = strip_accents(str(v))
        for k, code in mapping.items():
            if k in nv and code not in res:
                res.append(code)
    return res if res else None


def resolve_screen_types(values: list[str] | str | None) -> list[str] | None:
    if not values:
        return None
    if isinstance(values, str):
        values = [values]
    res: list[str] = []
    for v in values:
        nv = strip_accents(str(v))
        if "man hinh lon" in nv or "phong lon" in nv or "mhl" in nv or "imax" in nv:
            if "Màn hình lớn" not in res:
                res.append("Màn hình lớn")
        elif "phong nho" in nv or "phong thuong" in nv:
            for t in ("2D", "3D"):
                if t not in res:
                    res.append(t)
        elif "3d" in nv:
            if "3D" not in res:
                res.append("3D")
        elif "2d" in nv:
            if "2D" not in res:
                res.append("2D")
    return res if res else None


def _apply_mart_filters(
    df: pd.DataFrame,
    cinema_ids: list[str] | None = None,
    movie_title: str | None = None,
    screen_types: list[str] | None = None,
    screen_ids: list[str] | None = None,
    time_slots: list[str] | None = None,
    genres: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    thu_trong_tuan: int | None = None,
    cuoi_tuan: int | None = None,
    movie_strength: str | None = None,
) -> pd.DataFrame:
    sub = df
    cids = resolve_cinema_ids(cinema_ids)
    if cids:
        sub = sub[sub["rap_chieu"].isin(cids)]
    stypes = resolve_screen_types(screen_types)
    if stypes:
        sub = sub[sub["loai_phong"].isin(stypes)]
    if screen_ids:
        sub = sub[sub["phong_chieu"].isin(screen_ids)]
    slots = resolve_time_slots(time_slots)
    if slots:
        sub = sub[sub["khung_gio"].isin(slots)]
    if genres:
        g_norm = [strip_accents(g) for g in genres]
        sub = sub[sub["the_loai"].apply(lambda x: any(g in strip_accents(str(x)) for g in g_norm))]
    if movie_title:
        mt = strip_accents(movie_title)
        sub = sub[sub["ten_phim"].apply(lambda x: mt in strip_accents(str(x)))]
    if start_date:
        sub = sub[sub["show_date"] >= str(start_date)]
    if end_date:
        sub = sub[sub["show_date"] <= str(end_date)]
    if thu_trong_tuan is not None:
        sub = sub[sub["thu_trong_tuan"] == int(thu_trong_tuan)]
    if cuoi_tuan is not None:
        sub = sub[sub["cuoi_tuan"] == int(cuoi_tuan)]
    if movie_strength:
        ms = strip_accents(movie_strength)
        sub = sub[sub["do_manh_phim"].apply(lambda x: ms in strip_accents(str(x)))]
    return sub


def _compute_kpi_bundle(sub: pd.DataFrame, rev_sub: pd.DataFrame | None = None) -> dict[str, Any]:
    n_shows = int(len(sub))
    total_tickets = int(sub["so_ve_ban"].sum())
    total_seats = int(sub["suc_chua_phong"].sum())
    occ_weighted = round((total_tickets / total_seats * 100.0), 2) if total_seats > 0 else 0.0
    occ_mean = round(float(sub["occupancy_rate"].mean() * 100.0), 2) if n_shows > 0 else 0.0
    ticket_rev = float(sub["doanh_thu_ve"].sum())
    fb_rev_direct = float(sub["doanh_thu_fb_truc_tiep"].sum())
    total_rev = ticket_rev + fb_rev_direct
    rev_per_show = round(total_rev / n_shows, 0) if n_shows > 0 else 0.0
    ticket_rev_per_show = round(ticket_rev / n_shows, 0) if n_shows > 0 else 0.0
    fb_rev_per_show = round(fb_rev_direct / n_shows, 0) if n_shows > 0 else 0.0
    spp_direct = round(fb_rev_direct / total_tickets, 0) if total_tickets > 0 else 0.0
    sold_out_shows = int(sub["co_ban_het_ve"].sum())
    sold_out_rate = round(sold_out_shows / n_shows * 100.0, 2) if n_shows > 0 else 0.0

    bundle: dict[str, Any] = {
        "so_suat_chieu": n_shows,
        "so_ve_ban": total_tickets,
        "tong_ghe_mo_ban": total_seats,
        "ty_le_lap_day_pct": occ_weighted,
        "ty_le_lap_day_tb_suat_pct": occ_mean,
        "doanh_thu_ve_vnd": int(round(ticket_rev)),
        "doanh_thu_fb_truc_tiep_vnd": int(round(fb_rev_direct)),
        "tong_doanh_thu_truc_tiep_vnd": int(round(total_rev)),
        "doanh_thu_ve_moi_suat_vnd": int(ticket_rev_per_show),
        "doanh_thu_fb_moi_suat_vnd": int(fb_rev_per_show),
        "tong_doanh_thu_moi_suat_vnd": int(rev_per_show),
        "spp_truc_tiep_vnd": int(spp_direct),
        "so_suat_ban_het_ve": sold_out_shows,
        "ty_le_ban_het_ve_pct": sold_out_rate,
    }
    if rev_sub is not None and len(rev_sub) > 0:
        bundle["so_danh_gia"] = int(len(rev_sub))
        bundle["diem_danh_gia_tb"] = round(float(rev_sub["rating"].mean()), 2)
        bundle["ty_le_danh_gia_1_2_sao_pct"] = round(float((rev_sub["rating"] <= 2).mean() * 100.0), 2)
    return bundle


def _sample_show_citations(sub: pd.DataFrame, n: int = 3) -> list[dict[str, Any]]:
    if len(sub) == 0:
        return []
    picks = []
    ordered = sub.sort_values(["so_ve_ban", "show_date"], ascending=[False, False])
    idxs = [0]
    if len(ordered) >= 2:
        idxs.append(len(ordered) // 2)
    if len(ordered) >= 3:
        idxs.append(len(ordered) - 1)
    seen = set()
    for i in idxs[:n]:
        row = ordered.iloc[i]
        sid = str(row["show_id"])
        if sid in seen:
            continue
        seen.add(sid)
        picks.append({
            "loai": "show_id",
            "ma_goc": sid,
            "tom_tat": (
                f"{row['ten_rap']} ({row['rap_chieu']}) | {row['phong_chieu']} ({row['loai_phong']}) | "
                f"{row['show_date']} {row['khung_gio']} | Phim: {row['ten_phim']} | "
                f"Vé: {int(row['so_ve_ban'])}/{int(row['suc_chua_phong'])} ({row['occupancy_rate']*100:.1f}%) | "
                f"DT vé: {int(row['doanh_thu_ve']):,} đ"
            ),
        })
    return picks


# ==============================================================================
# TOOL 1: query_metrics (Tra cứu số liệu — Nhóm 1)
# ==============================================================================
def query_metrics(
    metrics: list[str] | None = None,
    cinema_ids: list[str] | None = None,
    movie_title: str | None = None,
    screen_types: list[str] | None = None,
    screen_ids: list[str] | None = None,
    time_slots: list[str] | None = None,
    genres: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    group_by: str | None = None,
) -> dict[str, Any]:
    mart = load_mart()
    sub = _apply_mart_filters(
        mart,
        cinema_ids=cinema_ids,
        movie_title=movie_title,
        screen_types=screen_types,
        screen_ids=screen_ids,
        time_slots=time_slots,
        genres=genres,
        start_date=start_date,
        end_date=end_date,
    )

    params = {
        "metrics": metrics or ["so_ve_ban", "ty_le_lap_day_pct", "doanh_thu_ve_vnd", "doanh_thu_fb_truc_tiep_vnd"],
        "cinema_ids": resolve_cinema_ids(cinema_ids),
        "movie_title": movie_title,
        "screen_types": resolve_screen_types(screen_types),
        "screen_ids": screen_ids,
        "time_slots": resolve_time_slots(time_slots),
        "genres": genres,
        "start_date": start_date,
        "end_date": end_date,
        "group_by": group_by,
    }

    if len(sub) == 0:
        return {
            "status": "empty",
            "tool_name": "query_metrics",
            "tham_so_loc": params,
            "ket_qua_tinh_toan": {
                "metrics": {},
                "cong_thuc_ap_dung": "Không tìm thấy suất chiếu phù hợp với bộ lọc.",
                "canh_bao_co_mau": "0 bản ghi khớp điều kiện.",
            },
            "pham_vi_thoi_gian": {"tu_ngay": start_date or "N/A", "den_ngay": end_date or "N/A", "mo_ta": "Không có dữ liệu"},
            "so_ban_ghi_quet": 0,
            "nguon_du_lieu": "data_clean/showtime_analytics_mart.csv",
            "trich_dan_ban_ghi_goc": [],
        }

    # Kết hợp điểm đánh giá nếu bộ lọc ở cấp rạp/thời gian
    rev_sub = None
    if metrics and any("danh_gia" in m or "rating" in m for m in metrics):
        rev = load_reviews()
        cids = resolve_cinema_ids(cinema_ids)
        if cids:
            rev = rev[rev["cinema_id"].isin(cids)]
        if start_date:
            rev = rev[rev["review_date"] >= str(start_date)]
        if end_date:
            rev = rev[rev["review_date"] <= str(end_date)]
        rev_sub = rev

    kpi = _compute_kpi_bundle(sub, rev_sub)

    breakdown: list[dict[str, Any]] = []
    valid_groups = {"rap_chieu", "ten_rap", "loai_phong", "khung_gio", "the_loai", "phong_chieu", "do_manh_phim"}
    if group_by in valid_groups:
        gcol = "ten_rap" if group_by == "rap_chieu" else group_by
        for gval, gdf in sub.groupby(gcol):
            gb = _compute_kpi_bundle(gdf)
            label = SLOT_LABEL_MAP.get(str(gval), str(gval)) if gcol == "khung_gio" else str(gval)
            breakdown.append({
                "nhom": label,
                "so_suat": gb["so_suat_chieu"],
                "so_ve_ban": gb["so_ve_ban"],
                "ty_le_lap_day_pct": gb["ty_le_lap_day_pct"],
                "doanh_thu_ve_vnd": gb["doanh_thu_ve_vnd"],
                "doanh_thu_fb_truc_tiep_vnd": gb["doanh_thu_fb_truc_tiep_vnd"],
                "spp_truc_tiep_vnd": gb["spp_truc_tiep_vnd"],
            })
        breakdown.sort(key=lambda x: x["ty_le_lap_day_pct"], reverse=True)

    n_rows = int(len(sub))
    warn = f"Cỡ mẫu nhỏ (n = {n_rows} < 30 suất chiếu), cần thận trọng khi diễn giải." if n_rows < 30 else None

    return {
        "status": "ok",
        "tool_name": "query_metrics",
        "tham_so_loc": params,
        "ket_qua_tinh_toan": {
            "metrics": kpi,
            "phan_ra_theo_nhom": breakdown,
            "cong_thuc_ap_dung": (
                "Tỷ lệ lấp đầy có trọng số = Σ(so_ve_ban) / Σ(suc_chua_phong) × 100%; "
                "SPP trực tiếp = Σ(doanh_thu_fb_truc_tiep) / Σ(so_ve_ban)"
            ),
            "canh_bao_co_mau": warn,
        },
        "pham_vi_thoi_gian": {
            "tu_ngay": str(sub["show_date"].min()),
            "den_ngay": str(sub["show_date"].max()),
            "mo_ta": f"Từ {sub['show_date'].min()} đến {sub['show_date'].max()}",
        },
        "so_ban_ghi_quet": n_rows,
        "nguon_du_lieu": "data_clean/showtime_analytics_mart.csv" + (" + data_clean/reviews_classified.csv" if rev_sub is not None else ""),
        "trich_dan_ban_ghi_goc": _sample_show_citations(sub, n=3),
    }


# ==============================================================================
# TOOL 2: compare_entities (So sánh đa chiều — Nhóm 2)
# ==============================================================================
def compare_entities(
    compare_type: str,
    entity_a: dict[str, Any],
    entity_b: dict[str, Any],
    label_a: str = "Nhóm A",
    label_b: str = "Nhóm B",
    common_filters: dict[str, Any] | None = None,
    stratify_by: str | None = None,
) -> dict[str, Any]:
    # Nhánh chuyên biệt: So sánh SPP bắp nước Online vs Quầy (từ tickets + concessions sạch)
    if compare_type == "channel_spp":
        cdf = load_channel_spp()
        yr = (common_filters or {}).get("year")
        sub = cdf[cdf["yr"] == int(yr)] if (yr and len(cdf) > 0) else cdf
        if len(sub) == 0:
            return {
                "status": "empty", "tool_name": "compare_entities",
                "tham_so_loc": {"compare_type": compare_type, "year": yr},
                "ket_qua_tinh_toan": {"metrics": {}, "cong_thuc_ap_dung": "Thiếu bảng channel_spp_by_year.csv"},
                "pham_vi_thoi_gian": {"tu_ngay": "N/A", "den_ngay": "N/A", "mo_ta": "Không có dữ liệu"},
                "so_ban_ghi_quet": 0, "nguon_du_lieu": "data_clean/channel_spp_by_year.csv", "trich_dan_ban_ghi_goc": [],
            }
        agg = sub.groupby("channel_grp", as_index=False).agg(
            tickets=("tickets", "sum"),
            total_bookings=("total_bookings", "sum"),
            fb_bookings=("fb_bookings", "sum"),
            fb_direct_vnd=("fb_direct_vnd", "sum"),
        )
        agg["attach_rate_pct"] = (agg["fb_bookings"] * 100.0 / agg["total_bookings"]).round(2)
        agg["spp_direct_vnd"] = (agg["fb_direct_vnd"] / agg["tickets"]).round(0).astype(int)
        row_on = agg[agg["channel_grp"] == "Online"].iloc[0]
        row_ct = agg[agg["channel_grp"] == "Quầy"].iloc[0]
        diff_spp = int(row_on["spp_direct_vnd"] - row_ct["spp_direct_vnd"])
        diff_pct = round(diff_spp / max(1, int(row_ct["spp_direct_vnd"])) * 100.0, 2)
        ratio = round(int(row_ct["spp_direct_vnd"]) / max(1, int(row_on["spp_direct_vnd"])), 2)
        yr_str = str(yr) if yr else "2024–2025"
        tu_ngay = f"{yr}-01-01" if yr else "2024-01-01"
        den_ngay = f"{yr}-12-31" if yr else "2025-12-31"
        return {
            "status": "ok",
            "tool_name": "compare_entities",
            "tham_so_loc": {"compare_type": "channel_spp", "year": yr},
            "ket_qua_tinh_toan": {
                "is_channel_spp": True,
                "label_a": f"Đặt Online ({yr_str})",
                "label_b": f"Tại Quầy ({yr_str})",
                "online": {
                    "tickets": int(row_on["tickets"]),
                    "total_bookings": int(row_on["total_bookings"]),
                    "attach_rate_pct": float(row_on["attach_rate_pct"]),
                    "fb_direct_vnd": int(round(row_on["fb_direct_vnd"])),
                    "spp_direct_vnd": int(row_on["spp_direct_vnd"]),
                },
                "quay": {
                    "tickets": int(row_ct["tickets"]),
                    "total_bookings": int(row_ct["total_bookings"]),
                    "attach_rate_pct": float(row_ct["attach_rate_pct"]),
                    "fb_direct_vnd": int(round(row_ct["fb_direct_vnd"])),
                    "spp_direct_vnd": int(row_ct["spp_direct_vnd"]),
                },
                "chenh_lech_spp_vnd": diff_spp,
                "chenh_lech_spp_pct": diff_pct,
                "ty_le_quay_vs_online": ratio,
                "cong_thuc_ap_dung": (
                    "SPP trực tiếp = Σ(concessions.amount sạch có booking_id) / Σ(tickets sạch theo kênh); "
                    "Attach Rate = Số booking có F&B / Tổng số booking vé × 100% (đã sửa 1.401 dòng lỗi đơn vị ×1.000 và khử 5.000 vé trùng)."
                ),
                "canh_bao_co_mau": None,
            },
            "pham_vi_thoi_gian": {"tu_ngay": tu_ngay, "den_ngay": den_ngay, "mo_ta": f"Năm {yr_str}"},
            "so_ban_ghi_quet": int(row_on["tickets"] + row_ct["tickets"]),
            "nguon_du_lieu": "data_clean/channel_spp_by_year.csv (tổng hợp từ tickets.csv + concessions.csv sạch)",
            "trich_dan_ban_ghi_goc": [
                {"loai": "channel_agg", "ma_goc": f"ONLINE-{yr_str}", "tom_tat": f"Online: {int(row_on['tickets']):,} vé | Attach {float(row_on['attach_rate_pct']):.2f}% | SPP {int(row_on['spp_direct_vnd']):,} đ/vé"},
                {"loai": "channel_agg", "ma_goc": f"QUAY-{yr_str}", "tom_tat": f"Quầy: {int(row_ct['tickets']):,} vé | Attach {float(row_ct['attach_rate_pct']):.2f}% | SPP {int(row_ct['spp_direct_vnd']):,} đ/vé"},
            ],
        }

    mart = load_mart()
    cf = common_filters or {}
    fa = {**cf, **entity_a}
    fb = {**cf, **entity_b}

    sub_a = _apply_mart_filters(mart, **fa)
    sub_b = _apply_mart_filters(mart, **fb)

    params = {
        "compare_type": compare_type,
        "label_a": label_a,
        "entity_a": entity_a,
        "label_b": label_b,
        "entity_b": entity_b,
        "common_filters": cf,
        "stratify_by": stratify_by,
    }

    if len(sub_a) == 0 or len(sub_b) == 0:
        return {
            "status": "empty",
            "tool_name": "compare_entities",
            "tham_so_loc": params,
            "ket_qua_tinh_toan": {
                "metrics": {},
                "cong_thuc_ap_dung": "Một trong hai nhóm so sánh không có dữ liệu khớp bộ lọc.",
                "canh_bao_co_mau": f"n_A = {len(sub_a)}, n_B = {len(sub_b)}",
            },
            "pham_vi_thoi_gian": {"tu_ngay": "N/A", "den_ngay": "N/A", "mo_ta": "Thiếu dữ liệu so sánh"},
            "so_ban_ghi_quet": int(len(sub_a) + len(sub_b)),
            "nguon_du_lieu": "data_clean/showtime_analytics_mart.csv",
            "trich_dan_ban_ghi_goc": [],
        }

    kpi_a = _compute_kpi_bundle(sub_a)
    kpi_b = _compute_kpi_bundle(sub_b)

    def _diff(va: float, vb: float) -> dict[str, Any]:
        delta = va - vb
        pct = round((delta / vb * 100.0), 2) if vb != 0 else None
        return {"nhom_a": va, "nhom_b": vb, "chenh_lech": round(delta, 2), "chenh_lech_pct": pct}

    diffs = {
        "ty_le_lap_day_pct": _diff(kpi_a["ty_le_lap_day_pct"], kpi_b["ty_le_lap_day_pct"]),
        "so_ve_ban": _diff(kpi_a["so_ve_ban"], kpi_b["so_ve_ban"]),
        "tong_doanh_thu_moi_suat_vnd": _diff(kpi_a["tong_doanh_thu_moi_suat_vnd"], kpi_b["tong_doanh_thu_moi_suat_vnd"]),
        "doanh_thu_ve_moi_suat_vnd": _diff(kpi_a["doanh_thu_ve_moi_suat_vnd"], kpi_b["doanh_thu_ve_moi_suat_vnd"]),
        "spp_truc_tiep_vnd": _diff(kpi_a["spp_truc_tiep_vnd"], kpi_b["spp_truc_tiep_vnd"]),
        "ty_le_ban_het_ve_pct": _diff(kpi_a["ty_le_ban_het_ve_pct"], kpi_b["ty_le_ban_het_ve_pct"]),
    }

    stratified: list[dict[str, Any]] = []
    if stratify_by == "do_manh_phim":
        for tier in ["Mạnh (Top 33%)", "Trung bình", "Yếu (Bottom 33%)"]:
            ta = sub_a[sub_a["do_manh_phim"] == tier]
            tb = sub_b[sub_b["do_manh_phim"] == tier]
            if len(ta) > 0 and len(tb) > 0:
                ka, kb = _compute_kpi_bundle(ta), _compute_kpi_bundle(tb)
                stratified.append({
                    "tang_phim": tier,
                    "n_a": ka["so_suat_chieu"],
                    "lap_day_a_pct": ka["ty_le_lap_day_pct"],
                    "n_b": kb["so_suat_chieu"],
                    "lap_day_b_pct": kb["ty_le_lap_day_pct"],
                    "chenh_lech_dpt": round(ka["ty_le_lap_day_pct"] - kb["ty_le_lap_day_pct"], 2),
                })

    n_total = int(len(sub_a) + len(sub_b))
    warn = None
    if len(sub_a) < 30 or len(sub_b) < 30:
        warn = f"Cảnh báo cỡ mẫu nhỏ: {label_a} (n={len(sub_a)}), {label_b} (n={len(sub_b)})."

    min_d = min(str(sub_a["show_date"].min()), str(sub_b["show_date"].min()))
    max_d = max(str(sub_a["show_date"].max()), str(sub_b["show_date"].max()))
    cits = _sample_show_citations(sub_a, n=2) + _sample_show_citations(sub_b, n=2)

    return {
        "status": "ok",
        "tool_name": "compare_entities",
        "tham_so_loc": params,
        "ket_qua_tinh_toan": {
            "label_a": label_a,
            "label_b": label_b,
            "metrics_a": kpi_a,
            "metrics_b": kpi_b,
            "so_sanh": diffs,
            "phan_tang_kiem_soat_nhieu": stratified,
            "cong_thuc_ap_dung": "Chênh lệch tuyệt đối Δ = A − B; Chênh lệch tương đối % = (A − B) / B × 100%",
            "canh_bao_co_mau": warn,
        },
        "pham_vi_thoi_gian": {
            "tu_ngay": min_d,
            "den_ngay": max_d,
            "mo_ta": f"Từ {min_d} đến {max_d}",
        },
        "so_ban_ghi_quet": n_total,
        "nguon_du_lieu": "data_clean/showtime_analytics_mart.csv",
        "trich_dan_ban_ghi_goc": cits,
    }


# ==============================================================================
# TOOL 3: get_next_week_forecast (Dự báo lấp đầy tuần tới — Nhóm 3)
# ==============================================================================
def get_next_week_forecast(
    cinema_id: str | None = None,
    week_start: str | None = None,
    screen_type: str | None = None,
    movie_title: str | None = None,
    day_of_week: int | None = None,
    target_hour: int | None = None,
    only_low_occupancy: bool = False,
    include_milp_comparison: bool = False,
) -> dict[str, Any]:
    fc = load_forecast()
    eval_map = load_model_eval()

    # Mặc định chọn tuần tiêu biểu Q4/2025 đã chạy tối ưu lịch (2025-11-10 -> 2025-11-16)
    ws = week_start or "2025-11-10"
    we = (pd.to_datetime(ws) + pd.Timedelta(days=6)).strftime("%Y-%m-%d")

    sub = fc[(fc["show_date"] >= ws) & (fc["show_date"] <= we)].copy()
    cids = resolve_cinema_ids(cinema_id)
    if cids:
        sub = sub[sub["rap_chieu"].isin(cids)]
    stypes = resolve_screen_types(screen_type)
    if stypes:
        sub = sub[sub["loai_phong"].isin(stypes)]
    if movie_title:
        mt = strip_accents(movie_title)
        sub = sub[sub["ten_phim"].apply(lambda x: mt in strip_accents(str(x)))]
    if day_of_week is not None:
        # pandas dayofweek: 0=Mon .. 5=Sat, 6=Sun
        dts = pd.to_datetime(sub["show_date"], errors="coerce")
        sub = sub[dts.dt.dayofweek == int(day_of_week)]
    if target_hour is not None:
        hrs = pd.to_datetime(sub["show_start"], errors="coerce").dt.hour
        exact_h = sub[hrs == int(target_hour)]
        if len(exact_h) > 0:
            sub = exact_h
        else:
            sub = sub[(hrs >= int(target_hour) - 1) & (hrs <= int(target_hour) + 1)]
    if only_low_occupancy:
        sub = sub[sub["ty_le_lap_day_du_bao"] < 15.0]

    params = {
        "cinema_id": cids[0] if cids else None,
        "week_start": ws,
        "week_end": we,
        "screen_type": stypes,
        "movie_title": movie_title,
        "only_low_occupancy": only_low_occupancy,
        "include_milp_comparison": include_milp_comparison,
    }

    if len(sub) == 0:
        return {
            "status": "empty",
            "tool_name": "get_next_week_forecast",
            "tham_so_loc": params,
            "ket_qua_tinh_toan": {
                "metrics": {},
                "mae_tham_chieu_q4_2025": eval_map,
                "cong_thuc_ap_dung": "Không tìm thấy suất dự báo trong tuần yêu cầu.",
                "canh_bao_co_mau": "0 suất dự báo.",
            },
            "pham_vi_thoi_gian": {"tu_ngay": ws, "den_ngay": we, "mo_ta": f"Tuần {ws} đến {we}"},
            "so_ban_ghi_quet": 0,
            "nguon_du_lieu": "data_clean/forecast_next_week.csv + model_evaluation_q4_2025.csv",
            "trich_dan_ban_ghi_goc": [],
        }

    total_shows = int(len(sub))
    pred_tickets = round(float(sub["so_ve_du_bao"].sum()), 1)
    total_cap = int(sub["suc_chua_phong"].sum())
    pred_occ_weighted = round(pred_tickets / total_cap * 100.0, 2) if total_cap > 0 else 0.0
    pred_rev = int(round(float(sub["doanh_thu_du_kien"].sum())))
    new_movie_shows = int((sub["phim_moi_tuan_dau"] == 1).sum())
    low_occ_shows = int((sub["ty_le_lap_day_du_bao"] < 15.0).sum())

    # Phân rã theo khung giờ
    by_slot = []
    for sl, g in sub.groupby("khung_gio"):
        t_pred = float(g["so_ve_du_bao"].sum())
        cap = int(g["suc_chua_phong"].sum())
        by_slot.append({
            "khung_gio": SLOT_LABEL_MAP.get(str(sl), str(sl)),
            "so_suat": int(len(g)),
            "ve_du_bao": round(t_pred, 1),
            "lap_day_du_bao_pct": round(t_pred / cap * 100.0, 2) if cap > 0 else 0.0,
            "doanh_thu_du_kien_vnd": int(round(float(g["doanh_thu_du_kien"].sum()))),
        })
    by_slot.sort(key=lambda x: x["lap_day_du_bao_pct"], reverse=True)

    # Top 3 suất cao nhất & thấp nhất
    top_hi = sub.sort_values("ty_le_lap_day_du_bao", ascending=False).head(2)
    top_lo = sub.sort_values("ty_le_lap_day_du_bao", ascending=True).head(2)
    cits = []
    for _, r in pd.concat([top_hi, top_lo]).drop_duplicates("show_id").head(4).iterrows():
        cits.append({
            "loai": "show_id",
            "ma_goc": str(r["show_id"]),
            "tom_tat": (
                f"{r['ten_rap']} | {r['phong_chieu']} ({r['loai_phong']}) | {r['show_date']} {r['khung_gio']} | "
                f"Phim: {r['ten_phim']} (Tuổi: {int(r['tuoi_phim'])}d) | "
                f"Dự báo: {r['so_ve_du_bao']:.1f}/{int(r['suc_chua_phong'])} vé ({r['ty_le_lap_day_du_bao']:.1f}%)"
            ),
        })

    milp_info = load_milp_summary() if (include_milp_comparison or (cids == ["C01"] and ws == "2025-11-10")) else []

    return {
        "status": "ok",
        "tool_name": "get_next_week_forecast",
        "tham_so_loc": params,
        "ket_qua_tinh_toan": {
            "metrics": {
                "so_suat_du_bao": total_shows,
                "tong_ve_du_bao": pred_tickets,
                "ty_le_lap_day_du_bao_pct": pred_occ_weighted,
                "doanh_thu_ve_du_kien_vnd": pred_rev,
                "so_suat_phim_moi_tuan_dau": new_movie_shows,
                "so_suat_nguy_co_lap_day_duoi_15pct": low_occ_shows,
            },
            "theo_khung_gio": by_slot,
            "mae_tham_chieu_q4_2025": eval_map,
            "so_sanh_lich_toi_uu_milp": milp_info,
            "cong_thuc_ap_dung": (
                "Dự báo trước 7 ngày (T-7) bằng LightGBM (MAE objective) huấn luyện trên nhu cầu không chặn; "
                "chặn cận trên min(predicted_tickets, suc_chua_phong). MAE Q4/2025: Toàn tập 4,151%, Phim mới tuần đầu 7,890%, Phim có lịch sử 2,689%."
            ),
            "canh_bao_co_mau": f"Cỡ mẫu nhỏ (n = {total_shows} < 30 suất)." if total_shows < 30 else None,
        },
        "pham_vi_thoi_gian": {"tu_ngay": ws, "den_ngay": we, "mo_ta": f"Tuần dự báo {ws} đến {we}"},
        "so_ban_ghi_quet": total_shows,
        "nguon_du_lieu": "data_clean/forecast_next_week.csv + model_evaluation_q4_2025.csv" + (" + lich_chieu_de_xuat_1_tuan.xlsx" if milp_info else ""),
        "trich_dan_ban_ghi_goc": cits,
    }


# ==============================================================================
# TOOL 4: summarize_theatre_reviews (Tóm tắt đánh giá khán giả — Nhóm 4)
# ==============================================================================
def summarize_theatre_reviews(
    cinema_id: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    topic_filter: str | None = None,
    sentiment_focus: str = "all",
    max_quotes: int = 4,
) -> dict[str, Any]:
    rev = load_reviews()
    cids = resolve_cinema_ids(cinema_id)
    sub = rev.copy()
    if cids:
        sub = sub[sub["cinema_id"].isin(cids)]
    if start_date:
        sub = sub[sub["review_date"] >= str(start_date)]
    if end_date:
        sub = sub[sub["review_date"] <= str(end_date)]
    if topic_filter:
        tf = strip_accents(topic_filter)
        sub = sub[sub["pred_topic"].apply(lambda x: tf in strip_accents(str(x)))]

    params = {
        "cinema_id": cids[0] if cids else None,
        "start_date": start_date,
        "end_date": end_date,
        "topic_filter": topic_filter,
        "sentiment_focus": sentiment_focus,
        "max_quotes": max_quotes,
    }

    if len(sub) == 0:
        return {
            "status": "empty",
            "tool_name": "summarize_theatre_reviews",
            "tham_so_loc": params,
            "ket_qua_tinh_toan": {
                "metrics": {},
                "cong_thuc_ap_dung": "Không tìm thấy đánh giá khán giả khớp bộ lọc.",
                "canh_bao_co_mau": "0 đánh giá.",
            },
            "pham_vi_thoi_gian": {"tu_ngay": start_date or "N/A", "den_ngay": end_date or "N/A", "mo_ta": "Không có dữ liệu"},
            "so_ban_ghi_quet": 0,
            "nguon_du_lieu": "data_clean/reviews_classified.csv",
            "trich_dan_ban_ghi_goc": [],
        }

    total_rev = int(len(sub))
    avg_rating = round(float(sub["rating"].mean()), 2)
    neg_cnt = int((sub["rating"] <= 2).sum())
    neg_pct = round(neg_cnt / total_rev * 100.0, 2)
    pos_cnt = int((sub["rating"] >= 4).sum())
    pos_pct = round(pos_cnt / total_rev * 100.0, 2)

    # Phân bố chủ đề NLP (Macro F1 = 0.9581)
    topic_rows = []
    for tp, g in sub.groupby("pred_topic"):
        n_tp = int(len(g))
        n_neg = int((g["rating"] <= 2).sum())
        topic_rows.append({
            "chu_de": str(tp),
            "so_danh_gia": n_tp,
            "ty_trong_pct": round(n_tp / total_rev * 100.0, 2),
            "so_tieu_cuc_1_2_sao": n_neg,
            "ty_le_tieu_cuc_pct": round(n_neg / n_tp * 100.0, 2) if n_tp > 0 else 0.0,
            "diem_tb": round(float(g["rating"].mean()), 2),
        })
    topic_rows.sort(key=lambda x: x["so_danh_gia"], reverse=True)

    # Kiểm tra cảnh báo SPC +2σ từ Hạng mục E
    spc = load_spc_alerts()
    spc_hits = []
    if len(spc) > 0:
        s_sub = spc[spc["cinema_id"].isin(cids)] if cids else spc
        for _, r in s_sub.head(5).iterrows():
            spc_hits.append({
                "cinema_id": str(r["cinema_id"]),
                "cinema_name": str(r["cinema_name"]),
                "thang": str(r["ym"]),
                "so_review_1_2_sao": int(r["neg_reviews"]),
                "ty_le_1_2_sao_pct": round(float(r["neg_pct"]), 2),
                "z_score": round(float(r["z_neg_cnt"]), 2),
            })

    # Chọn trích dẫn nguyên văn tiêu biểu (đã ẩn danh PII)
    q_df = sub
    if sentiment_focus == "negative" or (sentiment_focus == "all" and neg_pct >= 25.0):
        q_df = sub[sub["rating"] <= 2]
        if len(q_df) == 0:
            q_df = sub
    elif sentiment_focus == "positive":
        q_df = sub[sub["rating"] >= 4]
        if len(q_df) == 0:
            q_df = sub

    # Lấy đa dạng chủ đề nhất có thể
    q_df = q_df.sort_values(["rating", "review_date"], ascending=[True, False])
    picked_rows = []
    seen_topics = set()
    for _, r in q_df.iterrows():
        if len(picked_rows) >= max_quotes:
            break
        tp = str(r["pred_topic"])
        if tp not in seen_topics or len(picked_rows) < 2:
            seen_topics.add(tp)
            picked_rows.append(r)
    if len(picked_rows) < min(max_quotes, len(q_df)):
        for _, r in q_df.iterrows():
            if len(picked_rows) >= max_quotes:
                break
            if r["review_id"] not in {x["review_id"] for x in picked_rows}:
                picked_rows.append(r)

    cits = []
    for r in picked_rows:
        txt = str(r.get("review_text_clean", r.get("review_text", ""))).strip()
        cits.append({
            "loai": "review_id",
            "ma_goc": str(r["review_id"]),
            "tom_tat": f"[{r['review_date']} | {r['platform']} | {int(r['rating'])}★ | {r['pred_topic']}] \"{txt}\"",
        })

    return {
        "status": "ok",
        "tool_name": "summarize_theatre_reviews",
        "tham_so_loc": params,
        "ket_qua_tinh_toan": {
            "ten_rap": get_cinema_map().get(cids[0], "Toàn hệ thống 9 cụm rạp") if cids else "Toàn hệ thống 9 cụm rạp",
            "metrics": {
                "tong_so_danh_gia": total_rev,
                "diem_danh_gia_tb": avg_rating,
                "so_danh_gia_tieu_cuc_1_2_sao": neg_cnt,
                "ty_le_tieu_cuc_pct": neg_pct,
                "so_danh_gia_tich_cuc_4_5_sao": pos_cnt,
                "ty_le_tich_cuc_pct": pos_pct,
            },
            "phan_bo_chu_de_nlp": topic_rows,
            "canh_bao_spc_bat_thuong": spc_hits,
            "cong_thuc_ap_dung": (
                "Phân loại 6 chủ đề bằng mô hình NLP TF-IDF + LinearSVC (Hạng mục E, Macro F1 = 0,9581 trên 240 nhãn chuẩn); "
                "cảnh báo bất thường SPC khi Z-score > +2σ."
            ),
            "canh_bao_co_mau": f"Cỡ mẫu nhỏ (n = {total_rev} < 30 đánh giá)." if total_rev < 30 else None,
        },
        "pham_vi_thoi_gian": {
            "tu_ngay": str(sub["review_date"].min()),
            "den_ngay": str(sub["review_date"].max()),
            "mo_ta": f"Từ {sub['review_date'].min()} đến {sub['review_date'].max()}",
        },
        "so_ban_ghi_quet": total_rev,
        "nguon_du_lieu": "data_clean/reviews_classified.csv + hang_muc_e_q7_q8_results.xlsx",
        "trich_dan_ban_ghi_goc": cits,
    }
