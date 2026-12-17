# BÁO CÁO DỰ BÁO NHU CẦU LẤP ĐẦY & TỐI ƯU HÓA XẾP LỊCH CHIẾU (BG4 — HẠNG MỤC D)

- **Mã hồ sơ dự án:** `GLX-OPS-DA-08` — Phân tích & Tối ưu Vận hành Cụm rạp Galaxy Cinema (2024–2025)
- **Ngày lập báo cáo:** `2026-12-15`
- **Tài liệu & Mã nguồn tái lập 100%:**
  - Pipeline hợp nhất: `hang_muc_d_pipeline.py` (gọi tuần tự `src/step4_features_and_censored_d.py`, `src/step4_train_eval_q4_2025.py`, `src/step4_schedule_optimizer_d.py`)
  - Tập đặc trưng `T - 7 days`: `features_showtime_d.parquet` (`219.017` dòng × `44` cột)
  - Mô hình tốt nhất: `best_occupancy_model.pkl` (**LightGBM Regressor**, objective MAE)
  - Bảng & Biểu đồ đánh giá Q4/2025: `model_evaluation_q4_2025.xlsx`, `mae_comparison_q4.png`
  - Lịch chiếu đề xuất 1 tuần: `lich_chieu_de_xuat_1_tuan.xlsx`

---

## PHẦN 1. THIẾT KẾ ĐẶC TRƯNG TRƯỚC 7 NGÀY & XỬ LÝ NHU CẦU BỊ CẮT (RIGHT-CENSORED DEMAND)

### 1.1. Nguyên lý Hiện tượng Chặn trên (*Right-Censoring Bias*) & Cách xử lý
Trong vận hành rạp chiếu phim, số vé bán ra quan sát được $V_s$ của một suất chiếu $s$ luôn bị chặn trên bởi sức chứa vật lý phòng chiếu $G_s$:
$$V_s = \min(D_s^*,\; G_s)$$
trong đó $D_s^*$ là **nhu cầu thực (không quan sát được)**. Khi một suất chiếu bán hết vé ($\text{co\_ban\_het\_ve} = 1$, tức $V_s = G_s$), toàn bộ nhu cầu vượt quá $G_s$ bị "cắt cụt" (*right-censored*). Nếu huấn luyện mô hình học máy trực tiếp trên $V_s$, mô hình sẽ mắc **thiên lệch ước lượng thấp (downward bias)**:
- Đánh giá thấp sức hút thực sự của các phim ăn khách và khung giờ vàng cuối tuần.
- Khi dùng mô hình bị chệch thấp đó để tối ưu xếp lịch, thuật toán sẽ **không nhận ra lợi ích của việc nâng cấp phim hot từ phòng nhỏ 90 ghế lên phòng Màn hình lớn 260–300 ghế**, dẫn tới tiếp tục bỏ lỡ doanh thu.

**Phương pháp khắc phục (chỉ khớp trên tập Train `< 2025-10-01` để chống rò rỉ):**
Với các suất bán hết vé trong tập Train (`4.007` suất), nhu cầu thực không bị giới hạn được ước lượng theo phân phối chuẩn cắt phải (**Truncated Normal / Inverse Mills Ratio**) phân tầng theo `(loai_phong, khung_gio, cuoi_tuan, age_bin)`:
$$\widehat{E}[\text{Occ}_s^* \mid \text{Occ}_s^* \ge 1] = \hat{\mu}_g + \hat{\sigma}_g \cdot \frac{\phi(z_g)}{1 - \Phi(z_g)}, \quad z_g = \frac{1 - \hat{\mu}_g}{\hat{\sigma}_g}$$
Từ đó tính $\widehat{D}_s^* = \widehat{E}[\text{Occ}_s^*] \times G_s$ và **số vé mất đi do giới hạn sức chứa** $\text{lost\_tickets}_s = \max(0, \widehat{D}_s^* - G_s)$. Tập Hold-out Q4/2025 được khóa cứng (`lost_tickets_train = NaN`).

### 1.2. Thống kê Ước lượng Nhu cầu Thật & Số vé Mất đi (Tập Train `< 2025-10-01`)
Tổng cộng trên `191.522` suất Train có **`4.007` suất bán hết vé**, tương ứng ước lượng **`47.459,6` vé bị mất** do giới hạn sức chứa phòng chiếu (chi tiết đầy đủ tại `docs/bg4_lost_tickets_by_screen.csv` và `docs/bg4_lost_tickets_by_movie.csv`).

**Top 5 Phòng chiếu mất vé nhiều nhất (100% là phòng 2D nhỏ 90–110 ghế tại C01 & C02):**

| Phòng chiếu | Cụm rạp | Loại phòng | Sức chứa | Suất Sold-out | Vé thực bán | Nhu cầu ước lượng | Vé mất đi (`lost_tickets`) |
|---|---|---|---:|---:|---:|---:|---:|
| `C01-S6` | `C01` (Trung Tâm) | `2D` | 90 | 374 | 109.780 | 112.397,1 | **2.617,1** |
| `C01-S3` | `C01` (Trung Tâm) | `2D` | 90 | 257 | 99.649 | 102.060,1 | **2.411,1** |
| `C01-S2` | `C01` (Trung Tâm) | `2D` | 90 | 253 | 100.391 | 102.719,7 | **2.328,7** |
| `C01-S4` | `C01` (Trung Tâm) | `2D` | 110 | 207 | 113.095 | 115.218,9 | **2.123,9** |
| `C02-S2` | `C02` (Tân Bình) | `2D` | 90 | 218 | 88.242 | 90.346,5 | **2.104,5** |

**Top 5 Phim mất vé nhiều nhất (4/5 là phim thường `partner_title = 0` bị kẹt ở phòng nhỏ):**

| Mã phim | Tên phim | Thể loại | `partner_title` | Suất Sold-out | Vé mất đi (`lost_tickets`) |
|---|---|---|---:|---:|---:|
| `MV0021` | `Ngôi Hoa Gạo` | Kinh dị | 0 | 616 | **6.393,4** |
| `MV0125` | `Last Kingdom 2` | Hoạt hình | 0 | 363 | **3.758,7** |
| `MV0025` | `Hidden Rift` | Tình cảm | 0 | 220 | **2.419,6** |
hi
- **Lịch & Không gian:** `gio_chieu`, `khung_gio` (`Sang`, `Trua`, `Chieu`, `Gio_vang`, `Khuya`), `thu_trong_tuan`, `cuoi_tuan`, `le_tet` & `nghi_he` (nối từ `datasets_external/vn_holidays_2024_2025.csv`), `rap_chieu`, `phong_chieu`, `loai_phong`, `suc_chua_phong`, `base_price`, `so_suat_cung_phim_cung_ngay` (mật độ cạnh tranh nội bộ).
- **Đặc trưng trễ an toàn (`lag >= 7 days`):** `lag7_occ_movie_cinema_slot` (`[T-21, T-7]`), `lag7_occ_cinema_format_slot` (`[T-35, T-7]`), `lag7_occ_movie_all` (`[T-14, T-7]`).

---

## PHẦN 2. KẾT QUẢ MÔ HÌNH DỰ BÁO & ĐÁNH GIÁ ĐỘC LẬP TRÊN QUÝ 4/2025

### 2.1. Quy trình Phân tách Thời gian & Kiểm định Trượt 5-Fold CV
- **Tập Huấn luyện (`< 2025-10-01`):** **`191.522` suất** (`87,45%`), sắp xếp nghiêm ngặt theo thời gian và đánh giá siêu tham số bằng **5-Fold Rolling `TimeSeriesSplit`**.
- **Tập Kiểm tra Khóa cứng (`Q4/2025`: `2025-10-01` → `2025-12-31`):** **`27.495` suất** (`12,55%`, gồm `7.728` suất phim mới tuần đầu và `74` suất bán hết vé). Tuyệt đối không sử dụng cho bất kỳ bước tiền xử lý hay chọn tham số nào.
- **Biến mục tiêu & Chặn trần:** Huấn luyện trên `unconstrained_demand_train`; khi dự báo và chấm điểm trên thực tế, chặn cận trên $\hat{V}_s = \min(\max(0, \hat{D}_s), G_s)$ trước khi quy đổi ra tỷ lệ lấp đầy.
- **Kết quả 5-Fold Rolling CV (trên Train):** **LightGBM (`learning_rate=0.05, num_leaves=31, min_child_samples=40, n_estimators=350`)** đạt CV MAE = **`7,182%`**, vượt trội **Ridge Regression (`alpha=100.0`)** đạt CV MAE = **`9,546%`**.

### 2.2. Bảng So sánh Sai số Độc lập (MỘT LẦN DUY NHẤT) trên Hold-out Quý 4/2025

| Phân khúc đánh giá (Hold-out Q4/2025) | Số suất | Naive Baseline MAE Occ (Vé) | Ridge MAE Occ (Vé) | LightGBM MAE Occ (Vé) | Cải thiện LightGBM vs Baseline | Đạt mục tiêu (≥ 15%) |
|---|---:|---:|---:|---:|---:|---|
| **Toàn bộ tập Quý 4/2025** | 27.495 | 7,823% (12,49 vé) | 6,132% (8,47 vé) | **4,151% (5,68 vé)** | **−46,94%** | **ĐẠT** |
| **Phim mới tuần đầu (`tuoi_phim <= 7`)** | 7.728 | 10,643% (16,22 vé) | 10,685% (14,64 vé) | **7,890% (10,74 vé)** | **−25,86%** | **ĐẠT** |
| **Suất chiếu bán hết vé (`co_ban_het_ve == 1`)** | 74 | 73,313% (77,75 vé) | 51,766% (56,60 vé) | **44,343% (49,26 vé)** | **−39,52%** | **ĐẠT** |
| **Phim đã có lịch sử (`tuoi_phim > 7`)** | 19.767 | 6,720% (11,02 vé) | 4,352% (6,06 vé) | **2,689% (3,70 vé)** | **−59,98%** | **ĐẠT** |

![So sánh MAE trên Hold-out Q4/2025](mae_comparison_q4.png)

**Phân tích sai số chuyên sâu:**
- **Phim đã có lịch sử (`tuoi_phim > 7`):** LightGBM giảm tới **`59,98%`** sai số (MAE chỉ còn `2,689%` ≈ `3,70` vé/suất) nhờ khai thác mạnh tương tác phi tuyến giữa `lag7_occ_movie_all`, `lag7_occ_movie_cinema_slot` và `gio_chieu`.
- **Phim mới tuần đầu (`tuoi_phim <= 7` — bài toán Cold-start):** Mô hình tuyến tính Ridge gần như không thắng được Baseline (`-0,40%`), trong khi **LightGBM vẫn giảm được `25,86%` MAE** nhờ kết hợp đặc trưng thể loại × xuất xứ × khung giờ × mật độ suất chiếu.
- **Suất bán hết vé (`co_ban_het_ve == 1`):** Sai số còn cao (`44,34%`) vì phim bùng nổ đột biến ở `T - 7` chưa có tín hiệu đặt trước (chỉ `1` suất có vé đặt trước $\ge 7$ ngày), nhưng LightGBM vẫn giảm tới **`39,52%`** so với Baseline nhờ được huấn luyện trên mục tiêu `unconstrained_demand_train`.

---

## PHẦN 3. ĐỀ XUẤT LỊCH CHIẾU 1 TUẦN & ĐÁNH GIÁ TÁC ĐỘNG DOANH THU

### 3.1. Thiết kế Bài toán Tối ưu MILP (`scipy.optimize.milp`) & Xác nhận Ràng buộc
- **Phạm vi:** Rạp trọng điểm **Galaxy Trung Tâm (`C01`, 6 phòng, 790 ghế)** trong 1 tuần đầy đủ Quý 4/2025 (**`10/11/2025 – 16/11/2025`**).
- **Hàm mục tiêu:** Tối đa hóa tổng doanh thu vé dự kiến chấm trực tiếp bằng **`best_occupancy_model.pkl` (LightGBM)** và đơn giá vé thực thu lịch sử từ tập Train (đảm bảo so sánh công bằng *Model-on-Model*).
- **Kết quả kiểm tra 5/5 Ràng buộc Thực tế:**
  1. **Không chồng giờ & Dọn phòng ≥ 20 phút:** **PASS** — `0` vi phạm, khoảng trống nhỏ nhất đạt `25 phút` (khắc phục hoàn toàn lỗi `26.172` cặp chồng giờ của lịch cũ).
  2. **SLA Phim đối tác trên phòng Màn hình lớn (`C01-S1 ≥ 35%`):** **PASS** — đạt **`40,48%`** suất MHL.
  3. **SLA Mỗi phim hoạt động ≥ 1 suất/ngày:** **PASS** — `100%` phim đạt sàn tối thiểu.
  4. **Chống tự ăn mòn khán giả:** **PASS** — tối đa `2` phòng chiếu cùng 1 phim trong cùng khung giờ.
  5. **Không tăng tổng số suất vượt lịch thực tế:** **PASS** — `252 ≤ 274` suất (`-22` suất, tiết kiệm điện & nhân sự).

### 3.2. Trích mẫu Lịch chiếu Đề xuất (`lich_chieu_de_xuat_1_tuan.xlsx` — Thứ Bảy `15/11/2025`)

| Ngày | Phòng | Loại phòng (Ghế) | Giờ chiếu | Tên phim | Partner | Vé dự báo | Lấp đầy dự báo | Doanh thu dự kiến |
|---|---|---|---:|---|---:|---:|---:|---:|
| `2025-11-15` | `C01-S1` | Màn hình lớn (260) | `09:00–10:45` | `Hẹn Ba Chị Em 2` | 1 | 1,7 | 0,65% | 162.950 đ |
| `2025-11-15` | `C01-S1` | Màn hình lớn (260) | `14:30–16:15` | `Iron Legacy` | 0 | 7,6 | 2,92% | 740.358 đ |
| `2025-11-15` | `C01-S1` | Màn hình lớn (260) | `17:15–19:10` | `Golden Horizon` | 1 | 43,7 | 16,81% | 4.414.684 đ |
| `2025-11-15` | `C01-S1` | Màn hình lớn (260) | `20:00–21:55` | `Broken Orbit 2` | 0 | 18,2 | 7,00% | 1.939.239 đ |
| `2025-11-15` | `C01-S2` | 2D (90) | `17:15–19:10` | `Broken Orbit 2` | 0 | 22,0 | 24,44% | 1.875.064 đ |

### 3.3. Bảng Đối chiếu Tác động Doanh thu (Lịch Đề xuất MILP vs Lịch Thực tế — Cùng chấm LightGBM)

| Chỉ tiêu (`C01` — Tuần `10/11–16/11/2025`) | Lịch Thực tế (Dự báo ML) | Lịch Đề xuất MILP (Dự báo ML) | Chênh lệch (Δ) | Tăng trưởng (%) |
|---|---:|---:|---:|---:|
| **Số suất chiếu trong tuần** | 274 | **252** | −22 suất | −8,03% |
| **Tổng số vé dự báo (LightGBM)** | 1.715,5 vé | **2.248,0 vé** | **+532,5 vé** | **+31,04%** |
| **Tỷ lệ lấp đầy TB có trọng số** | 4,78% | **6,78%** | **+2,00 điểm %** | **+41,82%** |
| **Tổng doanh thu vé dự kiến (VNĐ)** | 133.019.792 đ | **173.496.517 đ** | **+40.476.725 đ** | **+30,43%** |

---d

## PHẦN 4. KHUYẾN NGHỊ TRIỂN KHAI CHO ĐỘI LẬP LỊCH RẠP CHIẾU PHIM

1. **Chu trình vận hành hàng tuần (`T - 7` → `T - 1`):**
   - **Thứ Hai sáng (`T - 7`):** Tự động chạy pipeline `hang_muc_d_pipeline.py` nạp dữ liệu sạch tuần vừa qua, chấm dự báo lấp đầy cho tuần kế tiếp và sinh bản nháp lịch tối ưu MILP cho 9 cụm rạp.
   - **Thứ Hai chiều:** Đội Lập lịch rà soát ràng buộc hợp đồng phát hành thực tế (`partner_title`), điều chỉnh ngoại lệ sự kiện/sneak show và trình Giám đốc Vận hành phê duyệt.
   - **Thứ Năm (`T - 1` trước cuối tuần):** Kích hoạt **Cơ chế Điều chỉnh Phòng chiếu Linh hoạt (Dynamic Room-Swap)** — dùng dữ liệu đặt vé sớm 24–48 giờ (`T - 2`) để hoán đổi ngay các phim mới tuần đầu vượt dự báo từ phòng 90 ghế (`C01-S2/S3/S6`) lên phòng 150–260 ghế, trực tiếp giải tỏa lượng vé mất đi tại các suất Sold-out.
2. **Chuẩn hóa lưới giờ chiếu theo thời lượng phim (`runtime_min + 20 phút`):** Loại bỏ lưới 135 phút cứng hiện hành đối với phim dài `140–155` phút để chấm dứt hoàn toàn `26.172` cặp chồng giờ, giúp tăng chất lượng vệ sinh phòng và giảm đánh giá 1–2 sao.
3. **Khai thác hiệu quả phòng Màn hình lớn:** Đàm phán chuyển cam kết `partner_title` từ tỷ trọng suất cứng sang ngưỡng sàn `35–40%` (tập trung ở khung giờ thấp/trung bình hoặc cho phim đối tác có sức hút thực tế), giải phóng khung giờ vàng 18h–22h cho phim ăn khách nhất của tuần để tối đa hóa tổng doanh thu (Vé + F&B).
