"""
Galaxy Cinema Operations BI Dashboard (GLX-OPS-DA-08 — Hạng mục F / BG6)
Chạy trực tiếp trên máy bằng Streamlit + Plotly:
  uv run --with streamlit --with plotly --with pandas --with numpy --with openpyxl streamlit run dashboard_cum_rap.py
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
MART_CSV = ROOT / "data_clean" / "showtime_analytics_mart.csv"
CINEMAS_CSV = ROOT / "datasets" / "cinemas.csv"
REVIEWS_CSV = ROOT / "datasets" / "online_reviews.csv"
EVAL_Q4_CSV = ROOT / "model_evaluation_q4_2025.csv"
SCHEDULE_XLSX = ROOT / "lich_chieu_de_xuat_1_tuan.xlsx"
E2_XLSX = ROOT / "hang_muc_e_q4_q6_results.xlsx"
E3_XLSX = ROOT / "hang_muc_e_q7_q8_results.xlsx"

st.set_page_config(
    page_title="Galaxy Cinema BI Dashboard | GLX-OPS-DA-08",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Clean Blue & White Executive CSS
st.markdown(
    """
    <style>
      .stApp { background-color: #f4f7fb; }
      div[data-testid="metric-container"] {
        background: #ffffff;
        border: 1px solid #dbe4f0;
        border-left: 4px solid #2563eb;
        border-radius: 10px;
        padding: 12px 16px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
      }
      .glx-banner {
        background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 100%);
        color: #ffffff;
        padding: 14px 20px;
        border-radius: 12px;
        margin-bottom: 14px;
      }
      .glx-alert-box {
        background: #eff6ff;
        border: 1px solid #93c5fd;
        border-left: 4px solid #2563eb;
        padding: 12px 16px;
        border-radius: 10px;
        margin-bottom: 14px;
        color: #0f172a;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def classify_review_topic(text: str) -> str:
    t = str(text or "").lower()
    if any(k in t for k in ["màn hình", "máy chiếu", "âm thanh", "nhòe", "rè", "vệt sáng", "mờ"]):
        return "Âm thanh/Hình ảnh"
    if any(k in t for k in ["ghế", "vệ sinh", "mùi", "sạch", "rộng", "lún", "máy lạnh", "điều hòa"]):
        return "Vệ sinh/Ghế ngồi"
    if any(k in t for k in ["bắp", "nước ngọt", "combo", "snack"]):
        return "Bắp nước"
    if any(k in t for k in ["nhân viên", "thái độ", "soát vé", "lịch sự", "thân thiện", "tận tình"]):
        return "Dịch vụ nhân viên"
    if any(k in t for k in ["giá vé", "app", "đặt vé", "thanh toán", "xếp lịch", "suất tối", "thứ ba", "đắt", "rẻ"]):
        return "Giá vé/Khuyến mãi & App"
    return "Chất lượng phim"


@st.cache_data(show_spinner="Đang nạp bộ dữ liệu sạch GLX-OPS-DA-08...")
def load_all_data():
    mart = pd.read_csv(MART_CSV, low_memory=False)
    cinemas = pd.read_csv(CINEMAS_CSV)
    mart = mart.merge(cinemas[["cinema_id", "cinema_name", "city"]], left_on="rap_chieu", right_on="cinema_id", how="left")
    mart["show_dt"] = pd.to_datetime(mart["show_date"])
    mart["ym"] = mart["show_dt"].dt.strftime("%Y-%m")
    mart["occ_pct"] = mart["occupancy_rate"] * 100.0
    mart["tong_dt_truc_tiep"] = mart["doanh_thu_ve"] + mart["doanh_thu_fb_truc_tiep"]

    reviews = pd.read_csv(REVIEWS_CSV)
    reviews["review_dt"] = pd.to_datetime(reviews["review_date"])
    reviews["ym"] = reviews["review_dt"].dt.strftime("%Y-%m")
    reviews["topic"] = reviews["review_text"].apply(classify_review_topic)
    reviews["is_neg"] = (reviews["rating"] <= 2).astype(int)
    reviews = reviews.merge(cinemas[["cinema_id", "cinema_name"]], on="cinema_id", how="left")

    eval_q4 = pd.read_csv(EVAL_Q4_CSV) if EVAL_Q4_CSV.exists() else pd.DataFrame()
    sched_prop = pd.read_excel(SCHEDULE_XLSX, sheet_name="Lich_Chieu_De_Xuat") if SCHEDULE_XLSX.exists() else pd.DataFrame()
    sched_comp = pd.read_excel(SCHEDULE_XLSX, sheet_name="So_Sanh_De_Xuat_vs_Thuc_Te") if SCHEDULE_XLSX.exists() else pd.DataFrame()
    q5_ch = pd.read_excel(E2_XLSX, sheet_name="2_Q5_FB_TheoKenh") if E2_XLSX.exists() else pd.DataFrame()
    q6_did = pd.read_excel(E2_XLSX, sheet_name="3_Q6_DiD_ThuBa_45k") if E2_XLSX.exists() else pd.DataFrame()
    q7_an = pd.read_excel(E3_XLSX, sheet_name="3_Q7_CanhBao_SPC_BatThuong") if E3_XLSX.exists() else pd.DataFrame()
    return mart, cinemas, reviews, eval_q4, sched_prop, sched_comp, q5_ch, q6_did, q7_an


mart, cinemas, reviews, eval_q4, sched_prop, sched_comp, q5_ch, q6_did, q7_an = load_all_data()

# ---------- Header Banner ----------
st.markdown(
    """
    <div class="glx-banner">
      <h2 style="margin:0;color:#fff;">🎬 GALAXY CINEMA — DASHBOARD VẬN HÀNH CỤM RẠP (GLX-OPS-DA-08)</h2>
      <div style="font-size:13px;opacity:0.92;margin-top:4px;">
        Hạng mục F (BG6) • Dữ liệu sạch 219.017 suất chiếu (2024–2025) • Dự báo LightGBM Q4/2025 (MAE 4,151%) • NLP Đánh giá (Macro F1 0,9581)
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar: Global Slicers + Data & Model Reliability Panel ----------
st.sidebar.header("🎛️ Bộ lọc Toàn cục (Global Slicers)")

max_dt = mart["show_dt"].max().date()
min_dt = mart["show_dt"].min().date()
preset = st.sidebar.radio(
    "Chọn nhanh giai đoạn",
    ["Toàn kỳ 2024–2025", "Quý 4/2025 (Hold-out)", "Tuần gần nhất (Tuần trước)", "Tùy chọn ngày"],
    index=0,
)
if preset == "Toàn kỳ 2024–2025":
    d_start, d_end = min_dt, max_dt
elif preset == "Quý 4/2025 (Hold-out)":
    d_start, d_end = pd.Timestamp("2025-10-01").date(), max_dt
elif preset == "Tuần gần nhất (Tuần trước)":
    d_start, d_end = (pd.Timestamp(max_dt) - pd.Timedelta(days=6)).date(), max_dt
else:
    d_range = st.sidebar.date_input("Khoảng ngày chiếu", value=(min_dt, max_dt), min_value=min_dt, max_value=max_dt)
    d_start, d_end = (d_range[0], d_range[1]) if isinstance(d_range, tuple) and len(d_range) == 2 else (min_dt, max_dt)

cinema_opts = ["Tất cả 9 cụm rạp"] + [f"{r.cinema_id} — {r.cinema_name}" for r in cinemas.itertuples()]
sel_cinema_lbl = st.sidebar.selectbox("Cụm rạp", cinema_opts)
sel_cinema = None if sel_cinema_lbl.startswith("Tất cả") else sel_cinema_lbl.split(" — ")[0]

avail_screens = sorted(mart[mart["rap_chieu"] == sel_cinema]["phong_chieu"].unique()) if sel_cinema else sorted(mart["phong_chieu"].unique())
sel_screen = st.sidebar.selectbox("Phòng chiếu", ["Tất cả phòng"] + avail_screens)

avail_genres = sorted(mart["the_loai"].unique())
sel_genre = st.sidebar.selectbox("Thể loại phim", ["Tất cả thể loại"] + avail_genres)

# Apply Global Filters
f_mart = mart[(mart["show_dt"].dt.date >= d_start) & (mart["show_dt"].dt.date <= d_end)].copy()
f_rev = reviews[(reviews["review_dt"].dt.date >= d_start) & (reviews["review_dt"].dt.date <= d_end)].copy()
if sel_cinema:
    f_mart = f_mart[f_mart["rap_chieu"] == sel_cinema]
    f_rev = f_rev[f_rev["cinema_id"] == sel_cinema]
if sel_screen != "Tất cả phòng":
    f_mart = f_mart[f_mart["phong_chieu"] == sel_screen]
if sel_genre != "Tất cả thể loại":
    f_mart = f_mart[f_mart["the_loai"] == sel_genre]

# Sidebar: Data & Model Reliability Panel
st.sidebar.markdown("---")
st.sidebar.subheader("🛡️ Minh bạch Độ tin cậy")
st.sidebar.markdown(
    f"""
    - **Tỷ lệ bản ghi hợp lệ:** `99,87%` *(đã khử 5.000 trùng PK, 0 orphan FK, sửa 472 ghế=0 & 1.401 F&B lỗi đơn vị)*
    - **Ngày cập nhật mới nhất:** `{max_dt}`
    - **Cỡ mẫu đang lọc:** **`{len(f_mart):,}` suất chiếu** & **`{len(f_rev):,}` đánh giá**
    - **MAE Dự báo LightGBM (Q4/2025):** **`4,151%`** *(`5,68` vé/suất, giảm `46,94%` so với Baseline)*
    - **Độ chính xác NLP (Q7):** **Macro F1 = `0,9581`** *(Gold Standard 240 mẫu)*
    """
)
if len(f_mart) < 30:
    st.sidebar.error(f"⚠️ CẢNH BÁO CỠ MẪU NHỎ (n = {len(f_mart)} < 30 suất): Các chỉ số trung bình có độ biến động cao, không nên ra quyết định cắt suất chỉ từ mẫu này.")

# ---------- 3 Executive Pages (Tabs) ----------
tab1, tab2, tab3 = st.tabs([
    "📊 Trang 1: Lấp đầy theo Rạp – Phòng – Giờ & Dự báo Tuần tới",
    "🍿 Trang 2: Doanh thu Vé & Bắp nước mỗi Suất (DiD Thứ Ba 45k)",
    "💬 Trang 3: Đánh giá Khán giả theo Chủ đề (NLP & Cảnh báo SPC)",
])

# ==================== TRANG 1 ====================
with tab1:
    if len(f_mart) == 0:
        st.warning("Không có suất chiếu nào khớp bộ lọc hiện tại.")
    else:
        w_occ = f_mart["so_ve_ban"].sum() * 100.0 / max(1, f_mart["suc_chua_phong"].sum())
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tỷ lệ Lấp đầy (Có trọng số)", f"{w_occ:.2f}%", f"Mean suất: {f_mart['occ_pct'].mean():.2f}%")
        c2.metric("Tổng Vé bán sạch", f"{int(f_mart['so_ve_ban'].sum()):,}", f"{len(f_mart):,} suất chiếu")
        c3.metric("Suất Bán hết vé (Sold-out)", f"{int(f_mart['co_ban_het_ve'].sum()):,}", f"{f_mart['co_ban_het_ve'].mean()*100:.2f}% tổng suất")
        c4.metric("Suất 0 vé (Công suất trống)", f"{int((f_mart['so_ve_ban']==0).sum()):,}", f"{(f_mart['so_ve_ban']==0).mean()*100:.2f}% tổng suất")

        # Fast < 2-minute Operational Insight: Lowest Room & Time Slot
        slot_room = (
            f_mart.groupby(["phong_chieu", "loai_phong", "khung_gio"], as_index=False)
            .agg(shows=("show_id", "count"), tickets=("so_ve_ban", "sum"), seats=("suc_chua_phong", "sum"))
        )
        slot_room["occ_pct"] = (slot_room["tickets"] * 100.0 / slot_room["seats"]).round(2)
        worst = slot_room.sort_values("occ_pct", ascending=True).iloc[0]
        st.markdown(
            f"""
            <div class="glx-alert-box">
              <strong>⚡ Phát hiện nhanh (&lt; 2 phút):</strong> Trong phạm vi đang lọc (<code>{d_start}</code> → <code>{d_end}</code>),
              điểm nghẽn lấp đầy thấp nhất là phòng <strong>{worst['phong_chieu']} ({worst['loai_phong']})</strong>
              khung giờ <strong>{worst['khung_gio']}</strong> — chỉ đạt <strong>{worst['occ_pct']:.2f}%</strong> ({int(worst['shows'])} suất).
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_l, col_r = st.columns([1.2, 1])
        with col_l:
            slot_order = ["Sang", "Trua", "Chieu", "Gio_vang", "Khuya"]
            hm = (
                f_mart.groupby(["phong_chieu", "khung_gio"])
                .apply(lambda g: g["so_ve_ban"].sum() * 100.0 / max(1, g["suc_chua_phong"].sum()), include_groups=False)
                .unstack("khung_gio")
                .reindex(columns=slot_order)
            )
            fig_hm = px.imshow(
                hm.head(15), text_auto=".1f", color_continuous_scale="Blues",
                title="Bản đồ nhiệt Tỷ lệ Lấp đầy (%): Phòng chiếu × Khung giờ",
                labels=dict(x="Khung giờ", y="Phòng chiếu", color="Occ %"),
            )
            fig_hm.update_layout(height=380, margin=dict(l=10, r=10, t=42, b=10))
            st.plotly_chart(fig_hm, use_container_width=True)

        with col_r:
            bottom10 = slot_room.sort_values("occ_pct", ascending=True).head(10).copy()
            bottom10["label"] = bottom10["phong_chieu"] + " • " + bottom10["khung_gio"]
            fig_bot = px.bar(
                bottom10, x="occ_pct", y="label", orientation="h", color="loai_phong",
                text="occ_pct", title="Top 10 Phòng × Khung giờ Lấp đầy Thấp nhất",
                color_discrete_sequence=["#2563eb", "#0ea5e9", "#64748b"],
            )
            fig_bot.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
            fig_bot.update_layout(height=380, yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=42, b=10))
            st.plotly_chart(fig_bot, use_container_width=True)

        st.subheader("📋 Bảng Xếp hạng (Phòng chiếu × Khung giờ) từ Lấp đầy Thấp nhất → Cao nhất")
        st.dataframe(
            slot_room.sort_values("occ_pct", ascending=True).rename(columns={
                "phong_chieu": "Phòng chiếu",
                "loai_phong": "Loại phòng",
                "khung_gio": "Khung giờ",
                "shows": "Số suất",
                "tickets": "Tổng vé",
                "seats": "Tổng ghế",
                "occ_pct": "Lấp đầy (%)",
            }),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("🔮 Đối chiếu Lấp đầy Thực tế vs Dự báo Tuần tới (Mô hình LightGBM + MILP — Rạp C01)")
        if not sched_comp.empty:
            st.dataframe(sched_comp, use_container_width=True, hide_index=True)
        if not sched_prop.empty:
            with st.expander("Xem chi tiết Lịch chiếu Đề xuất Tuần tới (C01 — 252 suất, 0 chồng giờ, +30,43% DT)"):
                st.dataframe(sched_prop.head(30), use_container_width=True, hide_index=True)

# ==================== TRANG 2 ====================
with tab2:
    if len(f_mart) == 0:
        st.warning("Không có dữ liệu khớp bộ lọc.")
    else:
        avg_tot = f_mart["tong_dt_truc_tiep"].mean()
        avg_ve = f_mart["doanh_thu_ve"].mean()
        spp_dir = f_mart["doanh_thu_fb_truc_tiep"].sum() / max(1, f_mart["so_ve_ban"].sum())
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("DT Trực tiếp TB / suất (Vé+F&B)", f"{avg_tot:,.0f} đ")
        c2.metric("DT Vé TB / suất", f"{avg_ve:,.0f} đ")
        c3.metric("SPP Trực tiếp (F&B / vé)", f"{spp_dir:,.0f} đ/vé", "Lưu ý: +27,01% F&B vãng lai")
        c4.metric("DiD Thứ Ba 45k (Occupancy)", "+5,41 điểm %", "Tổng DT +20,5k đ (p=0,547)")

        c_left, c_right = st.columns(2)
        with c_left:
            by_slot = f_mart.groupby("khung_gio", as_index=False).agg(
                dt_ve=("doanh_thu_ve", "mean"),
                dt_fb=("doanh_thu_fb_truc_tiep", "mean"),
            )
            fig_s = go.Figure()
            fig_s.add_bar(name="DT Vé TB/suất", x=by_slot["khung_gio"], y=by_slot["dt_ve"] / 1e6, marker_color="#2563eb")
            fig_s.add_bar(name="DT F&B Trực tiếp TB/suất", x=by_slot["khung_gio"], y=by_slot["dt_fb"] / 1e6, marker_color="#0ea5e9")
            fig_s.update_layout(barmode="stack", title="Doanh thu Vé & Bắp nước TB/suất theo Khung giờ (triệu đ)", height=360)
            st.plotly_chart(fig_s, use_container_width=True)

        with c_right:
            by_gen = f_mart.groupby("the_loai", as_index=False).agg(
                fb=("doanh_thu_fb_truc_tiep", "sum"),
                ve=("so_ve_ban", "sum"),
            )
            by_gen["spp"] = by_gen["fb"] / by_gen["ve"].clip(lower=1)
            fig_g = px.bar(
                by_gen.sort_values("spp"), x="spp", y="the_loai", orientation="h",
                title="Doanh thu Bắp nước trực tiếp / vé (SPP) theo Thể loại phim",
                labels=dict(spp="VNĐ / vé", the_loai="Thể loại"), color_discrete_sequence=["#1d4ed8"],
            )
            fig_g.update_layout(height=360)
            st.plotly_chart(fig_g, use_container_width=True)

        st.subheader("📈 Đánh giá Chương trình Thứ Ba 45k (DiD Trước & Sau 04/06/2024 vs T2–T4–T5)")
        wk = f_mart[f_mart["thu_trong_tuan"].isin([1, 2, 3, 4])].copy()
        if len(wk) > 0:
            wk["nhom"] = np.where(wk["thu_trong_tuan"] == 2, "Thứ Ba (Can thiệp 45k)", "T2–T4–T5 (Đối chứng)")
            mt = wk.groupby(["ym", "nhom"], as_index=False)["tong_dt_truc_tiep"].mean()
            fig_did = px.line(
                mt, x="ym", y="tong_dt_truc_tiep", color="nhom", markers=True,
                title="Xu hướng Tổng DT Trực tiếp / suất: Thứ Ba vs Ngày thường Đối chứng",
                color_discrete_map={"Thứ Ba (Can thiệp 45k)": "#1d4ed8", "T2–T4–T5 (Đối chứng)": "#64748b"},
            )
            fig_did.update_layout(height=340, yaxis_title="VNĐ / suất", xaxis_title="Tháng")
            st.plotly_chart(fig_did, use_container_width=True)
        if not q6_did.empty:
            st.dataframe(q6_did, use_container_width=True, hide_index=True)

# ==================== TRANG 3 ====================
with tab3:
    if len(f_rev) == 0:
        st.warning("Không có đánh giá nào khớp bộ lọc.")
    else:
        neg_pct = f_rev["is_neg"].mean() * 100.0
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tổng Đánh giá lọc", f"{len(f_rev):,}")
        c2.metric("Tỷ lệ Đánh giá 1–2 sao", f"{neg_pct:.2f}%", f"{int(f_rev['is_neg'].sum()):,} review xấu")
        c3.metric("Điểm Rating TB", f"{f_rev['rating'].mean():.2f} / 5,0")
        c4.metric("Độ chính xác NLP (Gold 240)", "Macro F1 = 0,9581", "Vượt ngưỡng ≥ 0,80")

        col_a, col_b = st.columns(2)
        with col_a:
            tp = f_rev.groupby("topic", as_index=False).agg(total=("review_id", "count"), neg=("is_neg", "sum"))
            tp["pos_neu"] = tp["total"] - tp["neg"]
            fig_tp = go.Figure()
            fig_tp.add_bar(name="1–2 sao (Tiêu cực)", x=tp["topic"], y=tp["neg"], marker_color="#dc2626")
            fig_tp.add_bar(name="3–5 sao", x=tp["topic"], y=tp["pos_neu"], marker_color="#3b82f6")
            fig_tp.update_layout(barmode="stack", title="Phân bố Chủ đề Đánh giá (NLP Hạng mục E)", height=370)
            st.plotly_chart(fig_tp, use_container_width=True)

        with col_b:
            m_rev = f_rev.groupby("ym", as_index=False).agg(neg_cnt=("is_neg", "sum"), neg_pct=("is_neg", lambda s: s.mean() * 100.0))
            m_occ = f_mart.groupby("ym", as_index=False).apply(
                lambda g: pd.Series({"occ_pct": g["so_ve_ban"].sum() * 100.0 / max(1, g["suc_chua_phong"].sum())}),
                include_groups=False,
            )
            m_join = m_rev.merge(m_occ, on="ym", how="left").sort_values("ym")
            ucl = m_join["neg_cnt"].mean() + 2.0 * m_join["neg_cnt"].std(ddof=1) if len(m_join) > 1 else m_join["neg_cnt"].max()

            fig_spc = go.Figure()
            fig_spc.add_bar(name="Số review 1–2★", x=m_join["ym"], y=m_join["neg_cnt"], marker_color="#ef4444", opacity=0.75)
            fig_spc.add_scatter(name="Occupancy (%)", x=m_join["ym"], y=m_join["occ_pct"], yaxis="y2", mode="lines+markers", line=dict(color="#1d4ed8", width=2.5))
            fig_spc.add_hline(y=ucl, line_dash="dot", line_color="#dc2626", annotation_text=f"SPC UCL +2σ ({ucl:.0f})")
            fig_spc.update_layout(
                title="Kiểm soát SPC Review 1–2★ vs Tỷ lệ Lấp đầy (%)",
                yaxis=dict(title="Số review 1–2★"),
                yaxis2=dict(title="Occupancy (%)", overlaying="y", side="right"),
                height=370,
            )
            st.plotly_chart(fig_spc, use_container_width=True)

        st.subheader("🚨 Danh sách Cảnh báo Bất thường SPC toàn hệ thống (Z-score ≥ 2,0)")
        if not q7_an.empty:
            st.dataframe(q7_an.head(10), use_container_width=True, hide_index=True)
