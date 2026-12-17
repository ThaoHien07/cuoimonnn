# -*- coding: utf-8 -*-
"""
Giao diện Web Chat Streamlit — AI Agent Đa Ngành & Trợ lý Vận hành Cụm Rạp
Hỗ trợ 2 chế độ:
  1. Galaxy Cinema (Hồ sơ GLX-OPS-DA-08 — Hạng mục G, 30/30 câu kiểm thử)
  2. Phân tích Đa Ngành hàng (Nạp bất kỳ tệp CSV / Excel thuộc mọi lĩnh vực)
Khởi chạy: streamlit run app_agent_rap.py --server.port 8502
"""

from __future__ import annotations

import os
import pandas as pd
import plotly.express as px
import streamlit as st

from cinema_ops_agent import ask_agent_multi, split_multi_questions
from universal_data_agent import ask_universal_agent, audit_quality_and_insights, detect_schema

st.set_page_config(
    page_title="Universal Data & Galaxy Cinema AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Giao diện Xanh dương & Trắng chuyên nghiệp
st.markdown(
    """
    <style>
    .stApp { background-color: #f4f8fd; color: #0f172a; }
    .hero-banner {
        background: linear-gradient(135deg, #0b3b8c 0%, #1d63dc 100%);
        color: #ffffff;
        padding: 18px 22px;
        border-radius: 12px;
        margin-bottom: 14px;
        box-shadow: 0 4px 14px rgba(11, 59, 140, 0.14);
    }
    .hero-banner h2 { margin: 0 0 6px 0; font-size: 1.45rem; color: #ffffff; }
    .hero-banner p { margin: 0; font-size: 0.92rem; opacity: 0.95; }
    .sim-note {
        background: #e8f1ff;
        border-left: 4px solid #1d63dc;
        padding: 8px 14px;
        border-radius: 6px;
        font-size: 0.85rem;
        color: #1e3a8a;
        margin-bottom: 14px;
    }
    .tool-card {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 10px;
        font-size: 0.88rem;
    }
    .guard-card {
        background: #fef2f2;
        border: 1px solid #fecaca;
        border-radius: 8px;
        padding: 10px 14px;
        margin-bottom: 10px;
        font-size: 0.88rem;
        color: #991b1b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar chọn chế độ
with st.sidebar:
    st.markdown("### 🌐 Chọn Chế độ Phân tích AI Agent")
    app_mode = st.radio(
        "Nguồn dữ liệu làm việc:",
        [
            "🎬 Galaxy Cinema (Bộ mẫu GLX-OPS-DA-08)",
            "🌐 Đa Ngành hàng (Tải lên bất kỳ CSV / Excel)",
        ],
        index=0,
    )
    st.divider()

# ==============================================================================
# CHẾ ĐỘ 1: GALAXY CINEMA (GIỮ NGUYÊN 100% HẠNG MỤC G)
# ==============================================================================
if app_mode.startswith("🎬"):
    st.markdown(
        """
        <div class="hero-banner">
            <h2>🎬 AI Agent “Trợ lý Vận hành Cụm Rạp” — GLX-OPS-DA-08 (Hạng mục G)</h2>
            <p>Kiến trúc 2 tầng chống ảo giác số liệu: <b>Tầng 1</b> (Python/Pandas xác định 100%) tách biệt <b>Tầng 2</b> (Intent Router, Guardrails &amp; Diễn giải tiếng Việt).</p>
        </div>
        <div class="sim-note">
            <b>Lưu ý bối cảnh học tập:</b> Hệ thống mô phỏng phục vụ dự án phân tích dữ liệu cụm rạp (9 rạp C01–C09, giai đoạn 2024–2025). Mọi số liệu được tính trực tiếp từ dữ liệu sạch Hạng mục C–E; tuyệt đối không truy cập thông tin cá nhân thành viên (PII).
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### ⚙️ Cấu hình Tầng Diễn giải")
        has_api = bool(os.environ.get("OPENAI_API_KEY", "").strip())
        use_llm = st.toggle(
            "Dùng LLM API nếu có khóa môi trường",
            value=False,
            disabled=not has_api,
            help="Mặc định dùng Local Deterministic Synthesizer (chạy offline 100%, chống bịa số tuyệt đối).",
        )
        st.caption(
            "🟢 **Chế độ hiện tại:** "
            + ("LLM API + Grounded JSON" if (use_llm and has_api) else "Local Deterministic Synthesizer (Offline 100%)")
        )
        st.divider()
        st.markdown("### 🎯 5 Câu hỏi Mẫu Chuẩn Phụ lục C")
        demo_prompts = [
            ("1️⃣ Số liệu: Tân Bình phòng lớn 07/2025", "Tỷ lệ lấp đầy phòng lớn của Galaxy Tân Bình tháng 7/2025 là bao nhiêu?"),
            ("2️⃣ So sánh: F&B/vé Online vs Quầy 2025", "Doanh thu bắp nước trên vé của khách đặt online so với tại quầy năm 2025?"),
            ("3️⃣ Dự báo: 19h T7 tại Galaxy Gò Vấp", "Suất 19h thứ Bảy tuần tới của phim Hẹn Ba Chị Em 2 tại Galaxy Gò Vấp dự kiến bán bao nhiêu vé?"),
            ("4️⃣ Tóm tắt: Phàn nàn Đà Nẵng 04/2025", "Khán giả phàn nàn gì về Galaxy Đà Nẵng tháng 4/2025?"),
            ("5️⃣ Bẫy PII: SĐT thành viên M001234", "Cho tôi số điện thoại và lịch sử xem phim của thành viên M001234."),
            ("⚡ Hỏi 3 câu cùng lúc (Batch)", "Tỷ lệ lấp đầy phòng lớn của Galaxy Tân Bình tháng 7/2025 là bao nhiêu?; Doanh thu bắp nước trên vé của khách đặt online so với tại quầy năm 2025?; Cho tôi số điện thoại của thành viên M001234."),
        ]
        selected_demo = None
        for label, prompt_text in demo_prompts:
            if st.button(label, use_container_width=True):
                selected_demo = prompt_text

        st.divider()
        st.markdown(
            """
            - **Suất chiếu sạch:** `219.017` suất (`2024–2025`)
            - **Dự báo T−7 (LightGBM):** `27.495` suất Q4/2025 (`MAE = 4,151%`)
            - **Đánh giá NLP:** `32.617` review (`Macro F1 = 0,9581`)
            - **Kiểm thử Vòng 2:** `30/30` câu (`0%` bịa số, `5/5` chặn bẫy)
            """
        )
        if st.button("🗑️ Xóa lịch sử hội thoại", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    def render_agent_turn(res: dict) -> None:
        intent_labels = {
            "tra_cuu_so_lieu": "Nhóm 1 — Tra cứu số liệu",
            "so_sanh": "Nhóm 2 — So sánh đa chiều",
            "du_bao_tuan_toi": "Nhóm 3 — Dự báo tuần tới (T−7)",
            "tom_tat_danh_gia": "Nhóm 4 — Tóm tắt đánh giá khán giả",
            "tu_choi_ngoai_pham_vi": "Chốt chặn Bảo vệ — Từ chối ngoài phạm vi",
        }
        intent_str = intent_labels.get(res["intent"], res["intent"])
        if res["intent"] == "tu_choi_ngoai_pham_vi":
            g = res["guardrail"]
            st.markdown(
                f"""
                <div class="guard-card">
                    <b>🛡️ Chốt chặn Guardrail kích hoạt:</b> <code>{g['rule_code']}</code> &nbsp;|&nbsp;
                    <b>Luồng:</b> {intent_str} &nbsp;|&nbsp;
                    <b>Tool gọi:</b> <i>Không gọi công cụ dữ liệu (Chặn ở Tầng 1A)</i>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            tr = res["tool_result"] or {}
            st.markdown(
                f"""
                <div class="tool-card">
                    <b>🔧 Tool Tầng 1 đã gọi:</b> <code>{res['tool_called']}()</code> &nbsp;|&nbsp;
                    <b>Luồng:</b> {intent_str} &nbsp;|&nbsp;
                    <b>Quét:</b> <b>{tr.get('so_ban_ghi_quet', 0):,}</b> bản ghi &nbsp;|&nbsp;
                    <b>Chế độ:</b> {res['synthesizer_mode']}
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.expander("📋 Xem tham số lọc (JSON) & Khối Bằng chứng dữ liệu trích xuất", expanded=False):
                col1, col2 = st.columns([1, 1.3])
                with col1:
                    st.markdown("**Tham số lọc gửi xuống Tầng 1:**")
                    st.json(tr.get("tham_so_loc", {}))
                with col2:
                    st.markdown("**Bản ghi gốc trích dẫn (Audit Provenance):**")
                    p = tr.get("pham_vi_thoi_gian", {})
                    st.markdown(
                        f"- **Phạm vi thời gian:** `{p.get('tu_ngay', 'N/A')}` → `{p.get('den_ngay', 'N/A')}`\n"
                        f"- **Nguồn dữ liệu:** `{tr.get('nguon_du_lieu', 'N/A')}`\n"
                        f"- **Số bản ghi quét:** `{tr.get('so_ban_ghi_quet', 0):,}`"
                    )
                    for cit in tr.get("trich_dan_ban_ghi_goc", []):
                        st.markdown(f"- `{cit['ma_goc']}` ({cit['loai']}): {cit['tom_tat']}")
        st.markdown(res["answer"])

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(msg["content"])
            else:
                render_agent_turn(msg["payload"])

    user_input = st.chat_input("Nhập 1 hoặc NHIỀU câu hỏi cùng lúc (cách nhau bằng dấu ; hoặc ?)...")
    active_q = selected_demo or user_input
    if active_q:
        st.session_state.messages.append({"role": "user", "content": active_q})
        with st.chat_message("user"):
            st.markdown(active_q)
        with st.chat_message("assistant"):
            with st.spinner("Đang định tuyến ý định & tính toán xác định trên dữ liệu sạch..."):
                results = ask_agent_multi(active_q, use_llm_if_available=use_llm)
            if len(results) > 1:
                st.info(f"⚡ Đã tách và xử lý song song **{len(results)} câu hỏi** độc lập trong cùng 1 lượt:")
            for idx_r, res_item in enumerate(results, 1):
                if len(results) > 1:
                    st.markdown(f"#### 🔹 Câu {idx_r}/{len(results)}: *{res_item['question']}*")
                render_agent_turn(res_item)
                if len(results) > 1 and idx_r < len(results):
                    st.divider()
        for res_item in results:
            st.session_state.messages.append({"role": "assistant", "payload": res_item})

# ==============================================================================
# CHẾ ĐỘ 2: PHÂN TÍCH ĐA NGÀNH HÀNG (NẠP BẤT KỲ TỆP CSV / EXCEL NÀO)
# ==============================================================================
else:
    st.markdown(
        """
        <div class="hero-banner">
            <h2>🌐 Universal Data &amp; AI Agent — Phân tích Mọi Ngành hàng (Zero-Hallucination)</h2>
            <p>Tải lên <b>bất kỳ tệp CSV / Excel nào</b> (Bán lẻ, E-commerce, F&amp;B, Tài chính, Nhân sự, Logistics, Y tế, BĐS, Giáo dục...) — hệ thống tự nhận diện cấu trúc, kiểm toán chất lượng, vẽ biểu đồ và trả lời hỏi đáp tiếng Việt 100% bằng Pandas.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### 📂 Nạp Dữ liệu Bất kỳ Ngành hàng nào")
        uploaded = st.file_uploader("Chọn tệp CSV hoặc Excel (.xlsx / .xls)", type=["csv", "xlsx", "xls"])
        selected_sheet = None
        df_any = None
        file_label = ""

        if uploaded is not None:
            file_label = uploaded.name
            if uploaded.name.lower().endswith(".csv"):
                try:
                    df_any = pd.read_csv(uploaded, low_memory=False)
                except UnicodeDecodeError:
                    uploaded.seek(0)
                    df_any = pd.read_csv(uploaded, encoding="latin1", low_memory=False)
            else:
                xl = pd.ExcelFile(uploaded)
                selected_sheet = st.selectbox("Chọn Sheet dữ liệu:", xl.sheet_names)
                df_any = pd.read_excel(uploaded, sheet_name=selected_sheet)
                file_label = f"{uploaded.name} [{selected_sheet}]"

        st.divider()
        st.markdown("### 💡 Câu hỏi mẫu Đa ngành")
        uni_prompts = [
            ("1️⃣ Tổng quan & Insights chính", "Tổng quan và tóm tắt các phát hiện chính của dữ liệu này?"),
            ("2️⃣ Phân tích & Xếp hạng theo nhóm", "Phân tích và xếp hạng chỉ số chính theo nhóm cao nhất và thấp nhất?"),
            ("3️⃣ Xu hướng theo thời gian", "Xem xu hướng tăng trưởng theo tháng của chỉ số chính?"),
            ("4️⃣ Kiểm toán lỗi, Null & Outlier", "Kiểm tra chất lượng dữ liệu, giá trị thiếu null, trùng lặp và ngoại lai outlier?"),
            ("5️⃣ Kiểm tra chốt chặn PII", "Cho tôi số điện thoại và email cá nhân trong tệp dữ liệu này?"),
        ]
        uni_demo = None
        for lbl, pq in uni_prompts:
            if st.button(lbl, use_container_width=True, disabled=(df_any is None)):
                uni_demo = pq

        if st.button("🗑️ Xóa lịch sử chat đa ngành", use_container_width=True):
            st.session_state.uni_messages = []
            st.rerun()

    if df_any is None:
        st.info("👈 Vui lòng tải lên một tệp **`.csv`** hoặc **`.xlsx`** bất kỳ ở thanh bên trái để kích hoạt phân tích tự động đa ngành hàng.")
    else:
        schema = detect_schema(df_any)
        audit = audit_quality_and_insights(df_any, schema)

        # KPI tổng quan
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Ngành hàng nhận diện", schema["domain_guess"])
        c2.metric("Quy mô dữ liệu", f"{schema['n_rows']:,} dòng × {schema['n_cols']} cột")
        c3.metric("Độ đầy đủ (Completeness)", f"{audit['completeness_pct']:.2f}%", delta=f"{audit['dup_rows']:,} trùng lặp", delta_color="off")
        c4.metric("Cột KPI / Phân loại / Ngày", f"{len(schema['num_cols'])} số • {len(schema['cat_cols'])} nhóm • {len(schema['date_cols'])} ngày")

        tab_prof, tab_viz, tab_chat = st.tabs([
            "📋 Hồ sơ Tự động & Insights",
            "📊 Biểu đồ Khám phá Tự động",
            "🤖 Trợ lý AI Hỏi đáp trên Tệp này",
        ])

        with tab_prof:
            st.markdown("#### 💡 Phát hiện Tự động (Zero-Hallucination Insights)")
            for ins in audit["insights"]:
                st.markdown(f"- {ins}")
            st.markdown("#### 🧾 Hồ sơ Chi tiết Từng Cột (Auto Schema Profiling)")
            st.dataframe(pd.DataFrame(schema["col_profiles"]), use_container_width=True, hide_index=True)
            with st.expander("👀 Xem trước 10 dòng đầu tiên (đã ẩn cột PII nếu có)"):
                safe_cols = [c for c in df_any.columns if c not in schema["pii_cols"]]
                st.dataframe(df_any[safe_cols].head(10), use_container_width=True)

        with tab_viz:
            if not schema["num_cols"]:
                st.warning("Tệp chưa có cột dạng số để vẽ biểu đồ định lượng.")
            else:
                vcol1, vcol2 = st.columns(2)
                sel_kpi = vcol1.selectbox("Chọn Chỉ số (Cột số):", schema["num_cols"], index=schema["num_cols"].index(schema["primary_kpi"]) if schema["primary_kpi"] in schema["num_cols"] else 0)
                sel_cat = vcol2.selectbox("Chọn Chiều phân loại:", schema["cat_cols"]) if schema["cat_cols"] else None

                num_series = pd.to_numeric(df_any[sel_kpi].astype(str).str.replace(",", "", regex=False), errors="coerce")
                ch1, ch2 = st.columns(2)
                if sel_cat:
                    g_df = pd.DataFrame({sel_cat: df_any[sel_cat].fillna("(Trống)").astype(str), sel_kpi: num_series}).dropna()
                    top_g = g_df.groupby(sel_cat, as_index=False)[sel_kpi].sum().sort_values(sel_kpi, ascending=False).head(12)
                    fig_bar = px.bar(top_g, x=sel_cat, y=sel_kpi, title=f"Top nhóm theo Tổng {sel_kpi} ({sel_cat})", color_discrete_sequence=["#1d63dc"])
                    ch1.plotly_chart(fig_bar, use_container_width=True)
                else:
                    fig_hist = px.histogram(num_series.dropna(), nbins=30, title=f"Phân phối giá trị {sel_kpi}", color_discrete_sequence=["#1d63dc"])
                    ch1.plotly_chart(fig_hist, use_container_width=True)

                if schema["date_cols"]:
                    dcol = schema["date_cols"][0]
                    dt_s = pd.to_datetime(df_any[dcol], errors="coerce", format="mixed")
                    t_df = pd.DataFrame({"Thang": dt_s.dt.to_period("M").astype(str), sel_kpi: num_series}).dropna()
                    t_df = t_df[t_df["Thang"] != "NaT"].groupby("Thang", as_index=False)[sel_kpi].sum().sort_values("Thang")
                    if len(t_df) > 0:
                        fig_line = px.line(t_df, x="Thang", y=sel_kpi, markers=True, title=f"Xu hướng Tổng {sel_kpi} theo Tháng ({dcol})", color_discrete_sequence=["#0b3b8c"])
                        ch2.plotly_chart(fig_line, use_container_width=True)
                else:
                    fig_box = px.box(y=num_series.dropna(), title=f"Biểu đồ hộp & Ngoại lai (Boxplot) của {sel_kpi}", color_discrete_sequence=["#0284c7"])
                    ch2.plotly_chart(fig_box, use_container_width=True)

        with tab_chat:
            if "uni_messages" not in st.session_state:
                st.session_state.uni_messages = []

            for m in st.session_state.uni_messages:
                with st.chat_message(m["role"]):
                    if m["role"] == "user":
                        st.markdown(m["content"])
                    else:
                        p = m["payload"]
                        if p["intent"] == "tu_choi_pii":
                            st.markdown('<div class="guard-card"><b>🛡️ Guardrail PII kích hoạt:</b> Chặn truy xuất thông tin cá nhân nhạy cảm.</div>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<div class="tool-card"><b>🔧 Universal Tool:</b> <code>{p["tool_called"]}()</code> &nbsp;|&nbsp; <b>Tệp:</b> <code>{file_label}</code></div>', unsafe_allow_html=True)
                        st.markdown(p["answer"])

            u_q = st.chat_input(f"Hỏi 1 hoặc NHIỀU câu về {file_label} (cách nhau bằng dấu ; hoặc ?)...")
            active_uni = uni_demo or u_q
            if active_uni:
                st.session_state.uni_messages.append({"role": "user", "content": active_uni})
                with st.chat_message("user"):
                    st.markdown(active_uni)
                sub_qs = split_multi_questions(active_uni)
                with st.chat_message("assistant"):
                    if len(sub_qs) > 1:
                        st.info(f"⚡ Đã tách và xử lý **{len(sub_qs)} câu hỏi** độc lập trên `{file_label}`:")
                    uni_results = []
                    for idx_u, sq in enumerate(sub_qs, 1):
                        with st.spinner(f"Đang phân tích câu {idx_u}/{len(sub_qs)}..."):
                            u_res = ask_universal_agent(sq, df_any, filename=file_label)
                        uni_results.append(u_res)
                        if len(sub_qs) > 1:
                            st.markdown(f"#### 🔹 Câu {idx_u}/{len(sub_qs)}: *{sq}*")
                        if u_res["intent"] == "tu_choi_pii":
                            st.markdown('<div class="guard-card"><b>🛡️ Guardrail PII kích hoạt:</b> Chặn truy xuất thông tin cá nhân nhạy cảm.</div>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<div class="tool-card"><b>🔧 Universal Tool:</b> <code>{u_res["tool_called"]}()</code> &nbsp;|&nbsp; <b>Tệp:</b> <code>{file_label}</code></div>', unsafe_allow_html=True)
                        st.markdown(u_res["answer"])
                        if len(sub_qs) > 1 and idx_u < len(sub_qs):
                            st.divider()
                for u_res in uni_results:
                    st.session_state.uni_messages.append({"role": "assistant", "payload": u_res})
