# BÁO CÁO KIỂM TRA TUÂN THỦ PHỤ LỤC A, PHỤ LỤC D & MỤC 10 ĐẠO ĐỨC DỮ LIỆU
**Mã hồ sơ dự án:** `GLX-OPS-DA-08` | **Thời điểm kiểm toán (Python Sandbox):** `17/12/2026 07:54`  
**Phạm vi kiểm tra:** Toàn bộ 8 tệp gốc (`datasets/`), dữ liệu sạch (`data_clean/`), dữ liệu bên ngoài (`datasets_external/`), mô hình `BG4`, Dashboard `BG6`, AI Agent `BG7` và toàn bộ báo cáo `.md`.

---

## TÓM TẮT KẾT QUẢ KIỂM TRA TUÂN THỦ (SCORECARD)

| Trụ cột kiểm tra | Trạng thái | Tóm tắt kết quả xác minh từ Python Sandbox |
| :--- | :---: | :--- |
| **1. Lược đồ 8 tệp gốc & Khóa ngoại (Phụ lục D)** | **✅ ĐẠT 100%** | 8/8 tệp khớp chính xác 100% tên cột & kiểu dữ liệu (`4,971,880` dòng); xử lý chuẩn `182,492` (`27.01%`) F&B thiếu `booking_id` & `2,331,252` (`60.02%`) vé thiếu `member_id`. |
| **2A. Bảo mật & Ẩn danh hóa PII (Mục 10.1)** | **✅ ĐẠT 100%** | `0` lệnh đọc `members.csv` trong Dashboard/Agent; `0` SĐT/email/member_id thật bị lộ trong toàn bộ báo cáo `.md` & `32,617` đánh giá đã ẩn danh. |
| **2B. Nguồn dữ liệu bên ngoài (Mục 10.2)** | **🟡 ĐẠT CẤU TRÚC (CẦN XÁC NHẬN LINK)** | 100% dòng có cột `source_url` & `collected_date`; ghi nhận `8` dòng trong `market_benchmarks_template.csv` cần mở link kiểm chứng tận nơi. |
| **3. Chuẩn Mô hình Dự báo (Phụ lục A — BG4)** | **✅ ĐẠT 100%** | Đúng đơn vị từng suất (`219,017` `show_id` duy nhất), mốc `T−7`, `0` ngày trùng Train/Test, giữ đủ `7,728` suất phim mới trong Q4/2025, hiệu chỉnh `47,459.6` vé bị cắt, giảm `46.94%` MAE. |

---

## 1. ĐỐI CHIẾU LƯỢC ĐỒ 8 TỆP GỐC & KHÓA NGOẠI (PHỤ LỤC D)

| Tệp gốc (`datasets/`) | Số dòng thực tế | Khớp lược đồ | Kiểu dữ liệu tiêu biểu | Kết quả |
| :--- | ---: | :---: | :--- | :---: |
| `cinemas.csv` | 9 | ✅ Khớp | `cinema_id:str, cinema_name:str, city:str, district:str, open_year:int64` | KHỚP 100% Phụ lục D |
| `screens.csv` | 46 | ✅ Khớp | `screen_id:str, cinema_id:str, screen_no:int64, screen_type:str, seats:int64` | KHỚP 100% Phụ lục D |
| `movies.csv` | 237 | ✅ Khớp | `movie_id:str, title:str, genre:str, origin:str, release_date:str...` | KHỚP 100% Phụ lục D |
| `showtimes.csv` | 219,017 | ✅ Khớp | `show_id:str, cinema_id:str, screen_id:str, movie_id:str, show_start:str...` | KHỚP 100% Phụ lục D |
| `tickets.csv` | 3,884,198 | ✅ Khớp | `ticket_id:str, booking_id:str, show_id:str, booking_ts:str, channel:str...` | KHỚP 100% Phụ lục D |
| `concessions.csv` | 675,756 | ✅ Khớp | `concession_id:str, cinema_id:str, txn_ts:str, booking_id:str, purchase_channel:str...` | KHỚP 100% Phụ lục D |
| `members.csv` | 160,000 | ✅ Khớp | `member_id:str, join_date:str, tier:str, gender:str, birth_year:int64...` | KHỚP 100% Phụ lục D |
| `online_reviews.csv` | 32,617 | ✅ Khớp | `review_id:str, cinema_id:str, review_date:str, platform:str, rating:int64...` | KHỚP 100% Phụ lục D |

### Xác minh xử lý Khóa ngoại & Giá trị trống đặc thù
- **`concessions.csv` thiếu `booking_id`:** `182,492` / `675,756` dòng (**27.01%** — khách mua bắp nước vãng lai không quét vé). **Cách xử lý đã kiểm chứng:** Tách rõ `SPP trực tiếp` (72,99% có `booking_id` nối tới suất) và phân bổ 27,01% F&B vãng lai về suất cùng `rạp × khung giờ` theo tỷ trọng vé khi tính `SPP toàn rạp` / `Tổng DT/suất` (tuyệt đối không loại bỏ gây hụt doanh thu).
- **`tickets.csv` thiếu `member_id`:** `2,331,252` / `3,884,198` dòng (**60.02%** — khách vãng lai không đăng nhập thành viên). **Cách xử lý đã kiểm chứng:** Giữ nguyên 100% khi tính `Occupancy Rate`, `ADR`, `RevShow`; chỉ lọc tập có `member_id` khi phân tích riêng hạng thành viên `Standard/VIP/VVIP` (và có ghi chú rõ tỷ lệ 60,02% khách vãng lai).

---

## 2. KIỂM TRA BẢO MẬT, ẨN DANH HÓA & NGUỒN NGOÀI (MỤC 10)

### 2.1. Kiểm toán Ẩn danh hóa & Bảo mật PII (Mục 10.1)
- **Kiểm tra tách biệt `members.csv` khỏi Dashboard (`BG6`) & AI Agent (`BG7`):** Phát hiện **`0`** tệp đọc `members.csv` → **✅ ĐẠT** (`members.csv` nằm hoàn toàn ngoài whitelist của `cinema_data_tools.py`, `cinema_ops_agent.py`, `app_agent_rap.py`, `dashboard_cum_rap.py`).
- **Kiểm tra rò rỉ PII trên toàn bộ báo cáo `.md`:** Phát hiện **`0`** tệp lộ SĐT/email/`member_id` thật → **✅ ĐẠT** (chỉ tồn tại mã giả định `M001234` / `M000001` trong ví dụ minh họa câu bẫy từ chối `DENY-01`).
- **Kiểm tra ẩn danh trích dẫn `review_text_clean` (`data_clean/reviews_classified.csv`):** Quét toàn bộ **`32,617`** đánh giá → còn **`0`** chuỗi SĐT/email chưa ẩn danh → **✅ ĐẠT 100%**.
- **Kiểm tra Prompt gửi LLM công cộng (`cinema_ops_agent.py`):** Chế độ mặc định là **Local Deterministic Synthesizer (Offline 100%)** không gửi dữ liệu ra ngoài; ngay cả khi bật API LLM tùy chọn, chỉ gửi JSON tổng hợp đã ẩn danh từ Tầng 1 và chặn tuyệt đối câu hỏi PII ở Guardrail Tầng 1A (`5/5` câu bẫy bị chặn ở Vòng 2).

### 2.2. Kiểm toán Nguồn Dữ liệu Bên ngoài (Mục 10.2)

| Tệp dữ liệu ngoài (`datasets_external/`) | Số dòng | Đủ `source_url` | Đủ `collected_date` | Ô còn chờ xác minh link | Trạng thái |
| :--- | ---: | :---: | :---: | :---: | :---: |
| `market_benchmarks_template.csv` | 11 | ✅ | ✅ | 8 | 🟡 Còn 8 ô cần mở link xác nhận |
| `vn_holidays_2024_2025.csv` | 190 | ✅ | ✅ | 0 | ✅ ĐẠT 100% |

---

## 3. KIỂM TRA TUÂN THỦ PHỤ LỤC A CHO MÔ HÌNH DỰ BÁO (`BG4`)

| Tiêu chí bắt buộc (Phụ lục A) | Kết quả đo thực tế từ `features_showtime_d.parquet` & `model_evaluation_q4_2025.csv` | Đánh giá |
| :--- | :--- | :---: |
| **1. Đơn vị dự báo là từng suất chiếu** | `219,017` dòng tương ứng đúng `219,017` `show_id` duy nhất (không dự báo ngày rồi chia đều). | **✅ ĐẠT** |
| **2. Mốc dự báo trước 7 ngày (`T − 7`)** | Toàn bộ biến trễ khóa `lag ≥ 7 ngày`, `prebooked_tickets_t7` lọc `booking_ts ≤ show_start - 7d`, `opening_weekend` chỉ mở khi `tuoi_phim ≥ 9`. | **✅ ĐẠT** |
| **3. Tập kiểm tra Quý 4/2025 đánh giá 1 lần** | Train: `191,522` suất (`≤ 2025-09-30 00:00:00`) vs Hold-out Test: `27,495` suất (`2025-10-01 00:00:00 → 2025-12-31 00:00:00`). | **✅ ĐẠT** |
| **4. Không trộn ngẫu nhiên cùng ngày Train/Test** | Số ngày giao nhau giữa Train và Test = **`0` ngày** (phân tách thời gian tuyệt đối + 5-Fold `TimeSeriesSplit`). | **✅ ĐẠT** |
| **5. Không bỏ phim mới khỏi tập kiểm tra** | Giữ nguyên **`7,728` suất phim mới tuần đầu (`tuoi_phim ≤ 7`)** trong Q4/2025 và tách báo cáo MAE riêng (`7,890%`, giảm `25,86%`). | **✅ ĐẠT** |
| **6. Xử lý nhu cầu bị cắt (Right-Censoring)** | Ước lượng `unconstrained_demand_train` chỉ trên Train (`4,007` suất hết vé → **`47,459.6` vé mất đi**); đánh giá riêng `74` suất bán hết vé ở Q4/2025. | **✅ ĐẠT** |
| **7. Vượt mục tiêu giảm ≥ 15% MAE vs Baseline** | Toàn tập Q4/2025: LightGBM **`4.151%`** vs Baseline **`7.823%`** (**giảm `46.94%`**); 4/4 phân khúc đạt mục tiêu. | **✅ ĐẠT** |

---

## 4. TỔNG HỢP ĐIỂM ĐẠT & ĐIỂM CẦN LƯU Ý TRƯỚC KHI NỘP BẢN CUỐI

### ✅ Các hạng mục đã ĐẠT TUYỆT ĐỐI (Không cần chỉnh sửa mã nguồn):
1. **100% lược đồ 8 tệp gốc (Phụ lục D)** khớp chuẩn từng cột, xử lý minh bạch `27,01%` F&B vãng lai và `60,02%` vé không gắn `member_id`.
2. **100% yêu cầu ẩn danh hóa & bảo mật PII (Mục 10.1):** Không rò rỉ SĐT/email/`member_id` thật trong báo cáo, Dashboard, hay AI Agent; `members.csv` bị chặn khỏi Agent.
3. **100% yêu cầu Phụ lục A cho mô hình dự báo (`BG4`):** Đúng đơn vị suất chiếu, `0` ngày chồng lấn Train/Test, giữ nguyên phim mới và xử lý đúng nhu cầu bị cắt chỉ trên tập Train.

### 🟡 Điểm duy nhất cần nhóm tự xác nhận thủ công trước khi nộp:
1. Tệp `market_benchmarks_template.csv` còn **8 dòng** đánh dấu `[CẦN KIỂM CHỨNG LINK GỐC]` — thành viên phụ trách thị trường cần mở đường dẫn công khai kiểm tra tận nơi và gỡ nhãn trước khi nộp bản cuối.