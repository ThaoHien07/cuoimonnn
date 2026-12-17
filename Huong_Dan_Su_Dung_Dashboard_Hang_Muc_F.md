# HƯỚNG DẪN SỬ DỤNG & KIỂM THỬ DASHBOARD VẬN HÀNH CỤM RẠP (BG6 — HẠNG MỤC F)

- **Mã hồ sơ:** `GLX-OPS-DA-08` | **Tệp ứng dụng:** `dashboard_cum_rap.py` (Streamlit + Plotly)
- **Địa chỉ truy cập cục bộ:** `http://localhost:8501/` | **Tệp đối soát tự động:** `src/verify_dashboard_5_kpis.py`

---

## 1. Mục tiêu, Chân dung Người dùng & Bố cục 3 Trang Dashboard

| Trang Dashboard | Người dùng mục tiêu (Persona) | Câu hỏi cần trả lời (< 2 phút) | Quyết định hành động ra ngay |
|---|---|---|---|
| **Trang 1:** Lấp đầy theo Rạp – Phòng – Giờ & Dự báo Tuần tới | **Quản lý Cụm rạp** & **Đội Lập lịch** | Phòng nào và khung giờ nào tại rạp đang lấp đầy thấp nhất tuần trước? Tuần tới cần đổi phòng nào? | Cắt/gộp suất 0 vé ở khung giờ thấp điểm; nâng phim hot tuần tới từ phòng nhỏ lên phòng lớn theo lịch MILP. |
| **Trang 2:** Doanh thu Vé & Bắp nước mỗi Suất | **Quản lý Vùng** & **Bộ phận F&B / Giá** | Tổng doanh thu mỗi suất (`Vé + F&B`) và `SPP` theo khung giờ/thể loại ra sao? Thứ Ba 45k có kéo F&B giảm? | Gắn Combo F&B 49k riêng ngày Thứ Ba; đẩy bán combo cho phim `Hoạt hình` và ưu đãi khung giờ `Khuya`. |
| **Trang 3:** Đánh giá Khán giả theo Chủ đề (NLP) | **Quản lý Vùng** & **Đội Kỹ thuật / Chất lượng** | Rạp nào bùng phát review 1–2★ vượt ngưỡng SPC `+2σ` về lỗi gì và lấp đầy có đang giảm theo? | Điều đội kỹ thuật kiểm tra máy chiếu/ghế tại rạp cảnh báo đỏ (như `C07` Đà Nẵng) và tạm chuyển phim hot khỏi phòng lỗi. |

```text
+-----------------------------------+------------------------------------------------------------------+
| SIDEBAR (BỘ LỌC & ĐỘ TIN CẬY)     | KHUNG CHÍNH (3 TAB CHỨC NĂNG)                                    |
| • Giai đoạn (Toàn kỳ / Q4 / Tuần) | [Tab 1] KPI Cards -> Hộp Tìm nhanh <2p -> Heatmap & Bottom 10    |
| • Cụm rạp (C01-C09)               |         -> Bảng đối chiếu Dự báo Tuần tới (LightGBM + MILP)      |
| • Phòng chiếu (động theo rạp)     | [Tab 2] KPI DT/SPP -> Stack Bar Khung giờ & Thể loại -> DiD T3   |
| • Thể loại phim (7 nhóm)          | [Tab 3] KPI Review -> Phân bố 6 Chủ đề NLP -> SPC +2σ vs Occ%    |
| • Minh bạch: 99,87% sạch | n<30!  |         -> Bảng Cảnh báo Rạp/Tháng Bất thường (Z-score >= 2.0)   |
+-----------------------------------+------------------------------------------------------------------+
```

---

## 2. Hướng dẫn Thao tác Nhanh (Quick Start Guide)

### 2.1. Khởi chạy Dashboard trên `localhost`
Mở PowerShell tại thư mục dự án và chạy lệnh:
```powershell
.\.venv_bi\Scripts\python.exe -m streamlit run dashboard_cum_rap.py --server.port 8501
```
Mở trình duyệt truy cập **`http://localhost:8501/`** (dữ liệu sạch 219.017 suất được cache tự động trong RAM).

### 2.2. Quy trình 3 bước tìm phòng & khung giờ lấp đầy thấp nhất tuần trước (< 2 phút)
1. **Bước 1 (15 giây):** Tại cột bên trái (**Global Slicers**), chọn **`Tuần gần nhất (Tuần trước)`** ở mục *Chọn nhanh giai đoạn*.
2. **Bước 2 (15 giây):** Tại ô **Cụm rạp**, chọn rạp cần kiểm tra (ví dụ: `C01 — Galaxy Trung Tâm` hoặc `C07 — Galaxy Đà Nẵng`).
3. **Bước 3 (30 giây):** Trên **Trang 1**, đọc ngay **Hộp xanh "⚡ Phát hiện nhanh (< 2 phút)"** chỉ rõ phòng & khung giờ thấp nhất, sau đó đối chiếu trực quan trên **Bản đồ nhiệt `Phòng × Khung giờ`** (ô nhạt màu nhất) và biểu đồ **Top 10 Phòng × Khung giờ Lấp đầy Thấp nhất** bên phải để quyết định cắt/gộp suất.

---

## 3. Bảng Đối soát 06 Chỉ số Chuẩn (Dashboard vs Báo cáo Hạng mục E)

Kiểm chứng tự động bằng `src/verify_dashboard_5_kpis.py` — **100% khớp tuyệt đối, sai lệch = `0.000000`**:

| STT | Chỉ số kiểm chứng cốt lõi | Giá trị trên Dashboard | Giá trị Báo cáo Hạng mục E | Sai lệch (Δ) | Trạng thái |
|---:|---|---:|---:|---:|---|
| 1 | Tổng số suất chiếu sạch (2024–2025) | `219.017` | `219.017` | `0.000000` | **PASS** |
| 2 | Mean Occupancy toàn hệ thống (%) | `13,021%` | `13,021%` | `0.000000` | **PASS** |
| 3 | Weighted Occupancy `C01` — Galaxy Trung Tâm (%) | `16,38%` | `16,38%` | `0.000000` | **PASS** |
| 4 | Weighted Occupancy `C08` — Galaxy Cần Thơ (%) | `8,04%` | `8,04%` | `0.000000` | **PASS** |
| 5 | Sai số MAE LightGBM trên Hold-out Q4/2025 (%) | `4,151%` | `4,151%` | `0.000000` | **PASS** |
| 6 | Độ chính xác phân loại NLP (Macro F1 — Gold 240) | `0,9581` | `0,9581` | `0.000000` | **PASS** |

---

## 4. Nhật ký Dùng thử 10 Phút (Usability Test Log & Refinements)

*Phiên dùng thử giả định với Quản lý rạp & Đội lập lịch (thời lượng 10 phút, hoàn thành tác vụ tìm điểm nghẽn tuần trước trong 48 giây):*

| STT | Vấn đề người dùng ngoài đội dễ nhầm lẫn | Phản hồi ghi nhận khi dùng thử | Điều chỉnh giao diện đã khắc phục trong `dashboard_cum_rap.py` |
|---:|---|---|---|
| **1** | Nhầm lẫn giữa **Tỷ lệ lấp đầy có trọng số ghế (`ΣVé / ΣGhế`)** và **trung bình cộng theo suất (`Mean`)**. | Quản lý rạp thắc mắc vì sao `C01` hiện `16,38%` ở chỗ này nhưng `19,55%` ở chỗ khác. | Ghi rõ nhãn chính **`Tỷ lệ Lấp đầy (Có trọng số)`** trên KPI Card 1 và đặt `Mean suất` làm chú thích phụ ngay bên dưới. |
| **2** | Khó nhận biết ngay khi bộ lọc hẹp làm **cỡ mẫu quá nhỏ ($n < 30$)**. | Khi lọc 1 phòng + 1 thể loại trong 1 tuần chỉ còn 6 suất, người dùng suýt kết luận vội. | Thêm **Hộp cảnh báo đỏ tự động** trong *Minh bạch Độ tin cậy* ngay khi `len(f_mart) < 30`, nhắc không ra quyết định cắt suất từ mẫu nhỏ. |
| **3** | Mất nhiều bước chọn ngày thủ công để xem nhanh **"tuần trước"**. | Người dùng phải kéo lịch chọn 2 mốc ngày mất ~1 phút. | Bổ sung nút chọn nhanh **`Tuần gần nhất (Tuần trước)`** và hộp **Phát hiện nhanh (< 2 phút)** tự động chỉ tên phòng/giờ thấp nhất. |
| **4** | Hiểu nhầm **SPP trực tiếp** trên Trang 2 là toàn bộ doanh thu bắp nước rạp. | Bộ phận F&B thấy `SPP` thấp hơn báo cáo tài chính tổng. | Ghi chú rõ `SPP Trực tiếp` kèm nhắc **`+27,01% F&B vãng lai`** không gắn `booking_id` ngay trên thẻ KPI Trang 2. |
