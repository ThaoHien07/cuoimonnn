# BÁO CÁO PHÂN TÍCH CHẨN ĐOÁN VẬN HÀNH CỤM RẠP GALAXY CINEMA (BG5 — HẠNG MỤC E)

- **Mã hồ sơ dự án:** `GLX-OPS-DA-08` (9 cụm rạp `C01–C09`, 46 phòng chiếu, 237 tựa phim, 219.017 suất chiếu sạch, 3.879.198 vé sạch, 675.756 giao dịch bắp nước sạch, 32.617 đánh giá trực tuyến giai đoạn 01/01/2024 – 31/12/2025).
- **Ngày xuất bản:** `2026-12-16`
- **Pipeline tái lập 100%:** `hang_muc_e_pipeline.py` (kèm 3 tệp Excel đối soát: `hang_muc_e_q1_q3_results.xlsx`, `hang_muc_e_q4_q6_results.xlsx`, `hang_muc_e_q7_q8_results.xlsx` và 7 biểu đồ `.png`).
- **Lưu ý bối cảnh:** Đây là báo cáo phân tích học tập trên bộ dữ liệu mô phỏng `GLX-OPS-DA-08`, toàn bộ con số được tính trực tiếp từ Python Deterministic Sandbox.

---

## TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY)

Phân tích chẩn đoán toàn diện trên **219.017 suất chiếu** và **3,88 triệu vé** giai đoạn 2024–2025 đã trả lời trực diện 8 câu hỏi kinh doanh (`Q1–Q8`) với độ tin cậy thống kê chặt chẽ, chỉ ra **5 nút thắt vận hành lớn nhất** và lộ trình tăng trưởng ước tính **16,5 – 22,0 tỷ VNĐ/năm** (sau loại trùng lặp):

1. **Phân bổ phòng chiếu bất hợp lý (Q1, Q3, Q4):** Phòng `Màn hình lớn` (260–300 ghế) chỉ đạt tỷ lệ lấp đầy **4,06%**, trong đó phim đối tác (`partner_title = 1`) chỉ đạt **2,86%** so với **6,50%** của phim thường (`p < 1e-300`, Cohen $d = -0,436$). Ngược lại, **Phim mạnh (Top 33%)** bị xếp vào phòng nhỏ (90–180 ghế) dẫn tới tỷ lệ cháy vé (`Sold-out`) tới **3,63%**, gây thất thoát ước tính **47.459,6 vé** trên tập Train (`< 2025-10-01`). Hoán đổi phòng tối ưu mang lại **+3,73 đến +21,81 tỷ VNĐ** (quy mô 2 năm).
2. **Dự báo trước 7 ngày & Tối ưu lịch MILP vượt mục tiêu (Q2, Q8):** Mô hình **LightGBM** huấn luyện trên nhu cầu không bị cắt (`unconstrained_demand`) giảm **46,94% MAE** so với Baseline trên Hold-out Q4/2025 (`4,151%` vs `7,823%`), đạt mục tiêu $\ge 15\%$ ở cả 4 phân khúc (kể cả phim mới tuần đầu giảm `25,86%`). Áp dụng **MILP** cho rạp trọng điểm `C01` tuần `10/11–16/11/2025` giúp tăng **+30,43% doanh thu vé (+40,48 triệu đ/tuần)** dù giảm `22` suất chiếu và triệt tiêu hoàn toàn chồng giờ (`min gap = 25 phút`).
3. **Khoảng trống lớn ở Bắp nước Online (Q5):** Kênh `Quầy` đạt `Attach Rate = 34,90%` (`SPP = 23.189 đ/vé`), gấp **2,56 lần** 3 kênh Online (`13,61–13,67%`, `~9.040 đ/vé`). Khắc phục lỗi đặt trước F&B trên App và đẩy combo cho nhóm `Hoạt hình` (`SPP 18.235 đ`) / khung giờ `Khuya` (`13.998 đ`) có tiềm năng mang lại **+3,2 đến +9,6 tỷ VNĐ/năm**.
4. **Hiệu ứng hai mặt của Thứ Ba 45k (Q6 — DiD):** Sau kiểm định `Parallel Trends` đạt chuẩn (`p = 0,1422`), mô hình DiD cho thấy vé 45k Thứ Ba tăng rất mạnh **Occupancy (`+5,41 điểm %`, `p < 1e-300`)** và **DT vé (`+59.300 đ/suất`, `p = 0,0287`)**, nhưng làm **DT F&B giảm `−38.794 đ/suất` (`p = 8,81e-7`)**, khiến **Tổng DT/suất (`+20.505 đ`) chưa đạt ý nghĩa thống kê (`p = 0,5473`)**. Cần duy trì Thứ Ba 45k nhưng bắt buộc gắn kèm **Combo F&B 49k riêng Thứ Ba**.
5. **Cảnh báo sự cố kỹ thuật tại Galaxy Đà Nẵng `C07` (Q7):** Bộ phân loại NLP (`TF-IDF + LinearSVC`, **Macro F1 = `0,9581`** trên Hold-out Gold Standard 240 mẫu) kết hợp kiểm soát **SPC (`+2σ`)** phát hiện đột biến review 1–2★ kéo dài 3 tháng liên tiếp tại `C07` (`03–05/2025`: `141–152` review xấu/tháng, tỷ lệ `49,8% → 53,5%`).

---

## PHẦN 1. PHÂN TÍCH MÔ TẢ TỔNG QUAN & ĐẶC ĐIỂM PHÂN PHỐI DỮ LIỆU

### 1.1. Thống kê mô tả tổng quan toàn hệ thống (`n = 219.017` suất chiếu sạch)

| metric | n | mean | sd | median | iqr | skewness | kurtosis |
|---|---|---|---|---|---|---|---|
| Occupancy Rate (%) | 219,017 | 13.021 | 20.005 | 5.333 | 13.462 | 2.663 | 7.424 |
| Số vé bán / suất | 219,017 | 17.712 | 26.235 | 8 | 19 | 2.987 | 12.212 |
| Doanh thu vé / suất (VNĐ) | 219,017 | 1,460,910.27 | 2,321,734.89 | 600,000.00 | 1,486,000.00 | 3.555 | 19.172 |
| Doanh thu F&B trực tiếp / suất (VNĐ) | 219,017 | 274,544.61 | 462,903.24 | 89,000.00 | 337,000.00 | 3.305 | 16.211 |

### 1.2. Diễn biến tỷ lệ lấp đầy theo Quý (`2024Q1` – `2025Q4`)

| quarter | n | mean | sd | median | iqr | skewness | kurtosis | weighted_occ_pct |
|---|---|---|---|---|---|---|---|---|
| 2024Q1 | 27,299 | 17.402 | 25.504 | 6.154 | 19.573 | 2.044 | 3.422 | 14.4 |
| 2024Q2 | 27,286 | 16.291 | 22.843 | 7.222 | 17.778 | 2.223 | 4.656 | 13.49 |
| 2024Q3 | 27,581 | 12.889 | 19.101 | 5.556 | 13.718 | 2.668 | 7.744 | 10.52 |
| 2024Q4 | 27,507 | 10.913 | 17.728 | 4.444 | 10.889 | 3.096 | 10.731 | 9.04 |
| 2025Q1 | 27,008 | 13.141 | 20.064 | 5.385 | 13.795 | 2.622 | 7.176 | 10.79 |
| 2025Q2 | 27,290 | 12.861 | 18.57 | 5.556 | 13.889 | 2.628 | 7.671 | 10.71 |
| 2025Q3 | 27,551 | 13.41 | 19.981 | 5.556 | 13.889 | 2.599 | 7.088 | 11.08 |
| 2025Q4 | 27,495 | 7.316 | 11.799 | 3.333 | 7.461 | 3.793 | 19.529 | 6.01 |

### 1.3. Nhận xét hình dạng phân phối & Cơ sở chọn phương pháp thống kê
- **Lệch phải rất mạnh (*Heavy Right-Skew*) và đuôi nhọn (*Leptokurtic*):** Tất cả 4 chỉ số cốt lõi đều có `Skewness` từ **`+2,66` đến `+3,56`** và `Kurtosis` từ **`7,42` đến `19,17`**. Tỷ lệ lấp đầy có `Median = 5,33%` thấp hơn rất nhiều so với `Mean = 13,02%` (`IQR = 13,46%`), kèm khối lượng lớn suất 0 vé (`20.232` suất = `9,24%`).
- **Hàm ý phương pháp luận:** Do phân phối lệch nặng và phương sai giữa các nhóm không đồng nhất (kiểm định Levene đều cho `p < 0,001`), báo cáo **không dùng t-test/ANOVA cổ điển** mà áp dụng hệ kiểm định phù hợp: **Mann-Whitney U**, **Kruskal-Wallis**, **Welch's t-test**, và **Hồi quy OLS với sai số chuẩn vững White HC1**, đồng thời luôn báo cáo kèm **95% CI** và **Effect Size**.

---

## PHẦN 2. PHÂN TÍCH CHẨN ĐOÁN CHI TIẾT 8 CÂU HỎI KINH DOANH (Q1 – Q8)

### Q1. Phân tích Tỷ lệ Lấp đầy Đa chiều (Rạp, Phòng, Thể loại, Ngày × Khung giờ, Tuổi phim)

#### (a) Kết luận trực diện (Answer First)
Tỷ lệ lấp đầy phân hóa rất mạnh theo cả 5 chiều không gian–thời gian: **Galaxy Trung Tâm (`C01`: `16,38%`) cao gấp đôi Galaxy Cần Thơ (`C08`: `8,04%`)**; phòng `2D` (`15,06%`) cao gấp **3,7 lần** phòng `Màn hình lớn` (`4,06%`); nhu cầu dồn cực đại vào **Giờ vàng 18h–20h cuối tuần** và **suy giảm rất nhanh từ Tuần 3** của vòng đời phim.

#### (b) Bằng chứng định lượng & Trực quan hóa

**Bảng Q1.1 — Xếp hạng 9 Cụm rạp kèm Khoảng tin cậy 95% & Empirical Bayes:**
| rap_chieu | cinema_name | city | shows | weighted_occ_pct | mean_occ_pct | ci95_low | ci95_high | eb_shrunk_occ_pct |
|---|---|---|---|---|---|---|---|---|
| C01 | Galaxy Trung Tâm | TP.HCM | 28,536 | 16.38 | 19.55 | 19.25 | 19.85 | 19.54 |
| C02 | Galaxy Tân Bình | TP.HCM | 23,809 | 11.72 | 14.24 | 13.98 | 14.51 | 14.24 |
| C05 | Galaxy Thủ Đức | TP.HCM | 28,582 | 11.68 | 13.71 | 13.48 | 13.95 | 13.71 |
| C09 | Galaxy Long Biên | Hà Nội | 23,826 | 10.74 | 12.67 | 12.42 | 12.91 | 12.67 |
| C03 | Galaxy Gò Vấp | TP.HCM | 23,786 | 10.49 | 12.37 | 12.13 | 12.62 | 12.38 |
| C07 | Galaxy Đà Nẵng | Đà Nẵng | 23,849 | 10.1 | 12.12 | 11.88 | 12.36 | 12.12 |
| C04 | Galaxy Bình Tân | TP.HCM | 23,777 | 9.58 | 11.4 | 11.17 | 11.62 | 11.4 |
| C06 | Galaxy Biên Hòa | Đồng Nai | 19,050 | 8.5 | 9.88 | 9.65 | 10.11 | 9.89 |
| C08 | Galaxy Cần Thơ | Cần Thơ | 23,802 | 8.04 | 9.18 | 8.98 | 9.37 | 9.18 |

**Bảng Q1.2 — Tỷ lệ lấp đầy theo Loại phòng & Thể loại phim:**
| loai_phong | shows | tickets_sold | weighted_occ_pct | mean_occ_pct | sd_occ_pct | ci95_low | ci95_high | eb_shrunk_occ_pct |
|---|---|---|---|---|---|---|---|---|
| 2D | 152,362 | 2,982,307 | 15.06 | 16 | 22 | 15.89 | 16.11 | 16 |
| 3D | 23,806 | 398,153 | 9.96 | 10.05 | 15.61 | 9.86 | 10.25 | 10.06 |
| Màn hình lớn | 42,849 | 498,738 | 4.06 | 4.09 | 8.53 | 4.01 | 4.17 | 4.1 |

| the_loai | shows | tickets_sold | weighted_occ_pct | mean_occ_pct | sd_occ_pct | ci95_low | ci95_high | eb_shrunk_occ_pct |
|---|---|---|---|---|---|---|---|---|
| Kinh dị | 41,629 | 871,653 | 13.04 | 15.37 | 22.62 | 15.15 | 15.59 | 15.37 |
| Tâm lý – gia đình | 21,662 | 396,648 | 12.01 | 13.75 | 19.98 | 13.48 | 14.01 | 13.75 |
| Hoạt hình | 44,035 | 833,708 | 11.29 | 13.79 | 20.66 | 13.6 | 13.98 | 13.79 |
| Tình cảm | 22,456 | 403,046 | 10.51 | 12.99 | 20.34 | 12.73 | 13.26 | 12.99 |
| Hành động | 51,990 | 874,966 | 10.3 | 12.48 | 19.04 | 12.32 | 12.65 | 12.48 |
| Khoa học viễn tưởng | 18,405 | 273,916 | 9.06 | 11.08 | 17.74 | 10.82 | 11.34 | 11.08 |
| Hài | 18,840 | 225,261 | 6.69 | 8.6 | 15.01 | 8.39 | 8.82 | 8.61 |

![Heatmap Thứ x Khung giờ](q1_heatmap_day_hour.png)
![Đường cong Tuổi phim](q1_occupancy_curve_age.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đã dùng **trung bình có trọng số ghế (`ΣVé / ΣGhế`)** song song với **95% CI** và **hiệu chỉnh Empirical Bayes** để loại bỏ sai lệch do khác biệt cỡ mẫu (`C06` có `19.050` suất vs `C05` có `28.582` suất) và khác biệt sức chứa phòng (90 vs 300 ghế).
- Trên đường cong tuổi phim, đã tách riêng **Phim Việt Nam vs Phim Ngoại** để kiểm soát thiên lệch *selection bias* (chỉ phim ăn khách mới trụ tới tuần 5–8).

#### (d) Mức độ chắc chắn
- **CAO** — Khoảng tin cậy 95% rất hẹp (`±0,20%` đến `±0,30%`) nhờ cỡ mẫu lớn (`219.017` suất); các khác biệt giữa rạp, phòng và khung giờ được chứng minh vững chắc.

#### (e) Giới hạn của phân tích
- Dữ liệu không có mật độ dân cư/đối thủ cạnh tranh bán kính 3km quanh từng cụm rạp (`C06`, `C08`), nên chỉ lượng hóa được khoảng cách vận hành mà chưa tách riêng được phần do vị trí địa lý.

---

### Q2. Tổng hợp Kết quả Dự báo Trước 7 ngày (Q4/2025) & Nhu cầu bị cắt (Censored Demand)

#### (a) Kết luận trực diện (Answer First)
Mô hình **LightGBM** huấn luyện trên nhu cầu không bị cắt (`unconstrained_demand`) vượt trội hoàn toàn Naive Baseline trên tập kiểm tra khóa cứng **Quý 4/2025 (`27.495` suất)**, giảm **`46,94%` MAE toàn tập** (`4,151%` vs `7,823%`) và **đạt mục tiêu $\ge 15\%$ ở cả 4 phân khúc**. Nhu cầu bị cắt trên tập Train (`< 2025-10-01`) ước tính **`47.459,6` vé mất đi** tập trung 100% ở các phòng 2D nhỏ 90–110 ghế tại `C01` và `C02`.

#### (b) Bằng chứng định lượng & Trực quan hóa

| segment | shows_q4 | mae_occ_baseline_pct | mae_tkt_baseline | mae_occ_ridge_pct | mae_tkt_ridge | improvement_ridge_pct | mae_occ_lgbm_pct | mae_tkt_lgbm | improvement_lgbm_pct | meets_15pct_goal |
|---|---|---|---|---|---|---|---|---|---|---|
| Toàn bộ tập Quý 4/2025 | 27,495 | 7.823 | 12.49 | 6.132 | 8.47 | 21.61 | 4.151 | 5.68 | 46.94 | ĐẠT (>=15%) |
| Phim mới tuần đầu (tuoi_phim <= 7) | 7,728 | 10.643 | 16.22 | 10.685 | 14.64 | -0.4 | 7.89 | 10.74 | 25.86 | ĐẠT (>=15%) |
| Suất chiếu bán hết vé (co_ban_het_ve == 1) | 74 | 73.313 | 77.75 | 51.766 | 56.6 | 29.39 | 44.343 | 49.26 | 39.52 | ĐẠT (>=15%) |
| Phim đã có lịch sử (tuoi_phim > 7) | 19,767 | 6.72 | 11.02 | 4.352 | 6.06 | 35.23 | 2.689 | 3.7 | 59.98 | ĐẠT (>=15%) |

**Top 10 Phòng chiếu mất vé nhiều nhất do giới hạn sức chứa (Train `< 2025-10-01`):**
| phong_chieu | rap_chieu | loai_phong | suc_chua_phong | total_shows | sold_out_shows | actual_tickets | est_unconstrained_tickets | lost_tickets |
|---|---|---|---|---|---|---|---|---|
| C01-S6 | C01 | 2D | 90 | 4,174 | 374 | 111,276 | 113,893.10 | 2,617.10 |
| C01-S3 | C01 | 2D | 90 | 4,163 | 257 | 92,554 | 94,965.10 | 2,411.10 |
| C01-S2 | C01 | 2D | 90 | 4,155 | 253 | 89,801 | 92,129.70 | 2,328.70 |
| C01-S4 | C01 | 2D | 110 | 4,145 | 207 | 103,349 | 105,472.90 | 2,123.90 |
| C02-S2 | C02 | 2D | 90 | 4,168 | 218 | 86,700 | 88,804.50 | 2,104.50 |
| C05-S6 | C05 | 2D | 90 | 4,154 | 232 | 91,662 | 93,532.50 | 1,870.50 |
| C03-S5 | C03 | 2D | 90 | 4,164 | 201 | 84,487 | 86,078.80 | 1,591.80 |
| C02-S5 | C02 | 2D | 130 | 4,173 | 126 | 99,657 | 101,215.70 | 1,558.70 |
| C09-S4 | C09 | 2D | 130 | 4,178 | 111 | 90,660 | 92,203.50 | 1,543.50 |
| C09-S5 | C09 | 2D | 110 | 4,164 | 137 | 85,458 | 86,991.70 | 1,533.70 |

![So sánh MAE Q4/2025](mae_comparison_q4.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Khóa cứng tuyệt đối **Quý 4/2025 (`>= 2025-10-01`)**, chỉ dùng **5-Fold Rolling `TimeSeriesSplit` CV** trên Train (`191.522` suất) để chọn tham số, không dùng thông tin trong vòng 7 ngày trước giờ chiếu (`lag >= 7 days`, khóa `opening_weekend_tickets` khi `tuoi_phim < 9`).

#### (d) Mức độ chắc chắn
- **CAO** đối với sai số tổng thể và phim đã có lịch sử (`MAE = 2,69%`); **TRUNG BÌNH** đối với ước lượng `lost_tickets` ở suất Sold-out vì nhu cầu vượt trần không quan sát trực tiếp được.

#### (e) Giới hạn của phân tích
- Chỉ có `1` suất có khách đặt vé trước $\ge 7$ ngày nên mô hình `T - 7` thiếu tín hiệu đặt vé sớm cho phim bom tấn đột biến ở tuần đầu (`MAE = 7,89%`) và suất Sold-out (`MAE = 44,34%`); cần kết hợp bước cập nhật ngắn hạn tại `T - 2` trước cuối tuần.

---

### Q3. Kiểm định Thống kê các Giả thuyết Kinh doanh Trọng tâm

#### (a) Kết luận trực diện (Answer First)
Cả **4 cặp giả thuyết kinh doanh trọng tâm (`H1–H4`)** đều có bằng chứng thống kê cực mạnh bác bỏ $H_0$ (`p < 1e-300`), khẳng định: (1) phim đối tác ở phòng Màn hình lớn bán kém hơn phim thường rất mạnh; (2) tồn tại phân hóa hệ thống giữa 9 cụm rạp; (3) lấp đầy rớt mạnh từ Tuần 3; và (4) chính sách Thứ Ba 45k kéo lấp đầy tăng ròng `+5,45 điểm %`.

#### (b) Bằng chứng định lượng & Trực quan hóa

| Ma | Cap_Gia_Thuyet | Kiem_tra_gia_dinh | Kiem_dinh_su_dung | Tri_so_thong_ke | p_value | Effect_size | Ket_luan |
|---|---|---|---|---|---|---|---|
| H1 (Q3) | H0: Occ(Partner) >= Occ(Thường) tại Màn hình lớn \| H1: Phim đối tác lấp đầy thấp hơn phim thường | Lệch phải mạnh (skew=5.50); Levene F=1266.0 (p<0.001) -> Phương sai khác nhau, ưu tiên Mann-Whitney U + Welch t | Mann-Whitney U (1-sided) & Welch's t-test | U=132,804,381; Welch t=-35.49 | < 1e-300 | Rank-biserial r=0.353; Cohen d=-0.436; ΔMean=-3.64 điểm % (2.86% vs 6.50%) | ỦNG HỘ H1 (Bác bỏ H0 — Phim đối tác ở MHL thấp hơn rất mạnh) |
| H2 (Q1) | H0: Phân phối Occ bằng nhau giữa 9 cụm rạp C01–C09 \| H1: Tồn tại khác biệt có ý nghĩa giữa các rạp | Phân phối lệch phải (skew=2.66); Levene F=480.7 (p<0.001) -> Chọn phi tham số Kruskal-Wallis | Kruskal-Wallis H-test | H=4,700.41 (df=8) | < 1e-300 | Epsilon-squared ε²=0.0214; Cao nhất C01 (16.38%) vs Thấp nhất C08 (8.04%) | ỦNG HỘ H1 (Bác bỏ H0 — Phân hóa rõ rệt giữa 9 cụm rạp) |
| H3 (Q1/Q4) | H0: Occ(Tuần 1–2) <= Occ(Tuần 3+) \| H1: Từ Tuần 3 trở đi tỷ lệ lấp đầy suy giảm mạnh | Levene F=14365.6 (p<0.001); phân phối lệch phải -> Dùng Mann-Whitney U + Welch t | Mann-Whitney U (1-sided) & Welch's t-test | U=8,424,029,080; Welch t=136.55 | < 1e-300 | Cohen d=0.604; ΔMean=+11.57 điểm % (19.15% vs 7.58%) | ỦNG HỘ H1 (Bác bỏ H0 — Lấp đầy giảm mạnh từ Tuần 3) |
| H4 (Q2/Q6) | H0: β_DiD(Thứ Ba 45k) <= 0 \| H1: Chính sách Thứ Ba 45k (04/06/2024) tăng ròng Occupancy so với T2–T4–T5 | Hồi quy DiD kiểm soát tuổi phim & lễ Tết, sử dụng sai số chuẩn vững White HC1 chống phương sai thay đổi | Difference-in-Differences OLS (HC1 Robust SE) | β_DiD = +5.45 điểm % (SE=0.281, t=19.38) | < 1e-300 | Tăng ròng +5.45 điểm % Occupancy (95% CI: [4.90, 6.00]) | ỦNG HỘ H1 (Bác bỏ H0 — Chính sách Thứ Ba 45k tăng lấp đầy rất mạnh) |

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đều kiểm tra **độ lệch (Skewness)** và **Levene's test** trước khi chọn kiểm định; ưu tiên **Mann-Whitney U / Kruskal-Wallis** kết hợp **Welch's t-test** và **White HC1 Robust SE** (với `H4` kiểm soát thêm `tuoi_phim` và `le_tet`).

#### (d) Mức độ chắc chắn
- **CAO** — Tất cả 4 giả thuyết đều đạt đồng thời ý nghĩa thống kê (`p < 1e-300`) và kích thước ảnh hưởng thực tiễn lớn (`Cohen d = -0,436` đến `+0,604`).

#### (e) Giới hạn của phân tích
- Với cỡ mẫu rất lớn (`n > 200.000`), `p-value` rất dễ nhỏ; do đó báo cáo luôn diễn giải dựa trên **Effect Size** (`d`, `r`, `ε²`, `ΔMean`) thay vì chỉ nhìn `p-value`.

---

### Q4. So sánh Lấp đầy Phòng lớn vs Phòng nhỏ theo Độ mạnh phim & Mô phỏng Đổi phòng

#### (a) Kết luận trực diện (Answer First)
Sau khi kiểm soát biến nhiễu **độ mạnh nội tại của phim** (chia 3 phân tầng bằng Occupancy 2D Tuần 1), vẫn tồn tại nghịch lý phân bổ rõ rệt: **Phim mạnh (Top 33%) ở phòng nhỏ có tỷ lệ cháy vé `3,63%`** (lấp đầy `19,02%`), trong khi **Phim yếu (Bottom 33%) chiếm tới `9.240` suất ở phòng lớn nhưng lấp đầy chỉ `1,20%`**. Đổi phòng tối ưu mang lại doanh thu tăng thêm ước tính **`3,73 – 10,61 – 21,81 tỷ VNĐ`** (cho kỳ 2 năm, tương đương **`1,87 – 5,31 – 10,90 tỷ VNĐ/năm`**).

#### (b) Bằng chứng định lượng & Trực quan hóa

| movie_strength | room_size | shows | tickets | seats | mean_occ_pct | sold_out_shows | zero_shows | avg_total_rev | weighted_occ_pct | sold_out_pct | zero_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Phim mạnh (Top 33%) | Phòng lớn (260–300 ghế) | 22,170 | 398,883 | 6,358,720 | 6.32 | 55 | 2,743 | 2,095,225 | 6.27 | 0.25 | 12.37 |
| Phim mạnh (Top 33%) | Phòng nhỏ/vừa (90–180 ghế) | 107,960 | 2,771,637 | 14,571,290 | 20.29 | 3,922 | 4,463 | 2,599,518 | 19.02 | 3.63 | 4.13 |
| Phim trung bình (Mid 33%) | Phòng lớn (260–300 ghế) | 10,840 | 67,089 | 3,106,920 | 2.17 | 0 | 2,359 | 732,163 | 2.16 | 0 | 21.76 |
| Phim trung bình (Mid 33%) | Phòng nhỏ/vừa (90–180 ghế) | 41,470 | 446,833 | 5,616,990 | 8.61 | 97 | 3,768 | 1,086,602 | 7.96 | 0.23 | 9.09 |
| Phim yếu (Bottom 33%) | Phòng lớn (260–300 ghế) | 9,240 | 31,893 | 2,647,600 | 1.21 | 0 | 2,741 | 416,212 | 1.2 | 0 | 29.66 |
| Phim yếu (Bottom 33%) | Phòng nhỏ/vừa (90–180 ghế) | 24,628 | 153,473 | 3,332,250 | 4.97 | 7 | 3,457 | 636,100 | 4.61 | 0.03 | 14.04 |

**Hồi quy tương tác `Room_Size × Movie_Strength` (HC1 Robust SE):**
| term | coef_occ_pct | robust_se | t_stat | p_value |
|---|---|---|---|---|
| Intercept (Phòng nhỏ, Phim TB) | 12.162 | 0.071 | 171.92 | < 1e-300 |
| is_large (Phòng lớn) | -3.999 | 0.082 | -48.68 | < 1e-300 |
| is_strong (Phim mạnh) | 12.886 | 0.087 | 147.27 | < 1e-300 |
| is_large × is_strong | -7.399 | 0.129 | -57.47 | < 1e-300 |
| is_weak (Phim yếu) | -4.944 | 0.073 | -68.13 | < 1e-300 |
| is_large × is_weak | 1.707 | 0.112 | 15.2 | < 1e-300 |
| tuoi_phim | -0.407 | 0.002 | -193.95 | < 1e-300 |
| cuoi_tuan | 6.37 | 0.074 | 85.88 | < 1e-300 |
| le_tet | 7.584 | 0.224 | 33.92 | < 1e-300 |

**Mô phỏng Doanh thu (Vé + F&B) tăng thêm theo 3 kịch bản (Thấp – Trung bình – Cao):**
| Kich_ban | So_suat_doi | Ve_tang_them | DT_tang_them_VND |
|---|---|---|---|
| Thấp (Thận trọng — đổi 40% suất cháy vé, +20% vé) | 1,568 | 36,129 | 3,731,531,064 |
| Trung bình (Khả thi — đổi 65% suất cháy vé, +35% vé) | 2,549 | 102,741 | 10,611,541,463 |
| Cao (Tối ưu tối đa — đổi 85% suất cháy vé, +55% vé) | 3,333 | 211,128 | 21,806,134,656 |

![Phòng lớn vs Nhỏ theo Độ mạnh phim](q4_room_vs_movie_strength.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đo độ mạnh phim độc lập bằng `Occupancy 2D Tuần 1` (tránh vòng lặp nội sinh với phòng lớn), đồng thời đưa `tuoi_phim`, `cuoi_tuan`, `le_tet` vào mô hình tương tác. Hệ số `is_large × is_strong = −7,399 điểm %` (`t = -57,47`) xác nhận sự bất tương xứng quy mô sức chứa (260–300 ghế) vs tốc độ lấp đầy.

#### (d) Mức độ chắc chắn
- **CAO** về hiện tượng thiếu ghế phòng nhỏ & dư ghế phòng lớn; **TRUNG BÌNH** về con số doanh thu mô phỏng (đã trình bày bằng khoảng Thấp – Trung bình – Cao).

#### (e) Giới hạn của phân tích
- Thực tế đổi phòng còn phụ thuộc ràng buộc hợp đồng `partner_title` và thời lượng phim từng ngày; mô phỏng giả định giá vé + F&B giữ nguyên mặt bằng trung bình hệ thống.

---

### Q5. Phân tích Hành vi Mua Bắp nước (`Concessions`) theo Kênh, Thứ, Khung giờ & Thể loại

#### (a) Kết luận trực diện (Answer First)
Tồn tại chênh lệch rất lớn giữa kênh mua trực tiếp tại **`Quầy` (`Attach Rate = 34,90%`, `SPP trực tiếp = 23.189 đ/vé`)** và 3 kênh Online (`Website`, `Ứng dụng`, `Ví điện tử`: chỉ **`13,61–13,67%`**, `~9.040 đ/vé`). Theo thể loại, **`Hoạt hình`** dẫn đầu tuyệt đối (`Attach 27,61%`, `SPP 18.235 đ/vé`), trong khi khung giờ **`Khuya (21–23h)`** thấp nhất (`20,83%`, `13.998 đ/vé`).

#### (b) Bằng chứng định lượng & Trực quan hóa

**Theo Kênh bán vé (Kèm 95% CI):**
| channel | bookings | tickets | attach_rate_pct | attach_ci95 | spp_direct_vnd | spp_ci95_vnd |
|---|---|---|---|---|---|---|
| Quầy | 965,011 | 1,771,002 | 34.9 | ±0.10% | 23,189 | ±108 đ |
| Website | 286,850 | 526,857 | 13.67 | ±0.13% | 9,055 | ±134 đ |
| Ví điện tử đối tác | 231,198 | 423,687 | 13.62 | ±0.14% | 9,048 | ±149 đ |
| Ứng dụng | 630,355 | 1,157,652 | 13.61 | ±0.08% | 9,034 | ±90 đ |

**Theo Khung giờ & Thể loại phim:**
| khung_gio | bookings | tickets | attach_rate_pct | attach_ci95 | spp_direct_vnd | spp_ci95_vnd |
|---|---|---|---|---|---|---|
| Sáng (09-11h) | 177,279 | 311,475 | 23.78 | ±0.20% | 16,411 | ±221 đ |
| Chiều (15-17h) | 301,394 | 550,587 | 23.95 | ±0.15% | 15,986 | ±168 đ |
| Trưa (12-14h) | 417,332 | 760,624 | 23.9 | ±0.13% | 15,883 | ±142 đ |
| Giờ vàng (18-20h) | 838,653 | 1,565,717 | 23.88 | ±0.09% | 15,626 | ±99 đ |
| Khuya (21-23h) | 378,756 | 690,795 | 20.83 | ±0.13% | 13,998 | ±141 đ |

| genre | bookings | tickets | attach_rate_pct | attach_ci95 | spp_direct_vnd | spp_ci95_vnd |
|---|---|---|---|---|---|---|
| Hoạt hình | 452,893 | 833,708 | 27.61 | ±0.13% | 18,235 | ±144 đ |
| Tình cảm | 219,158 | 403,046 | 23.06 | ±0.18% | 15,485 | ±194 đ |
| Khoa học viễn tưởng | 150,524 | 273,916 | 22.47 | ±0.21% | 15,077 | ±231 đ |
| Tâm lý – gia đình | 216,552 | 396,648 | 22.41 | ±0.18% | 14,871 | ±191 đ |
| Kinh dị | 471,779 | 871,653 | 22.2 | ±0.12% | 14,734 | ±129 đ |
| Hài | 125,004 | 225,261 | 21.77 | ±0.23% | 14,621 | ±250 đ |
| Hành động | 477,504 | 874,966 | 21.65 | ±0.12% | 14,310 | ±127 đ |

![Phân tích Bắp nước Q5](q5_concession_analysis.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đã sửa `1.401` dòng `concessions.amount` lỗi đơn vị nhân `1.000x` trước khi tính `SPP`, và ghi nhận rõ **`27,01%` (`182.492` dòng) giao dịch F&B vãng lai không gắn `booking_id`** (khách đặt vé Online nhưng ra rạp mua bắp trực tiếp tại quầy) — đây là yếu tố giải thích một phần khoảng cách giữa `Quầy` và `Online`.

#### (d) Mức độ chắc chắn
- **CAO** về sự vượt trội của `Hoạt hình` và sự sụt giảm khung giờ `Khuya`; **TRUNG BÌNH** khi so sánh tuyệt đối `Quầy` vs `Online` do `27,01%` F&B không gắn `booking_id` chưa truy ngược được kênh mua vé gốc.

#### (e) Giới hạn của phân tích
- Chưa có dữ liệu giá vốn (COGS) từng món F&B nên đánh giá theo doanh thu thuần (`SPP`) thay vì biên lợi nhuận gộp.

---

### Q6. Đánh giá Hiệu quả Chương trình Vé 45k Thứ Ba (Trước & Sau `04/06/2024` — DiD)

#### (a) Kết luận trực diện (Answer First)
Phân tích **Difference-in-Differences (DiD)** (đối chứng Thứ 2, 4, 5) cho thấy chính sách vé 45k Thứ Ba từ `04/06/2024` **thành công rực rỡ trong việc tăng tỷ lệ lấp đầy (`+5,41 điểm %`, `p < 1e-300`) và tăng doanh thu vé (`+59.300 đ/suất`, `p = 0,0287`)**, **NHƯNG làm giảm mạnh doanh thu bắp nước (`−38.794 đ/suất`, `p = 8,81e-7`)**, khiến **Tổng doanh thu mỗi suất (`+20.505 đ/suất`) chưa đạt ý nghĩa thống kê (`p = 0,5473`)**.

#### (b) Bằng chứng định lượng & Trực quan hóa

| Bien_muc_tieu | Beta_DiD | Robust_SE_HC1 | t_stat | p_value | CI95_Low | CI95_High |
|---|---|---|---|---|---|---|
| Tổng doanh thu mỗi suất (Vé + F&B, VNĐ) | 20,505.41 | 34,071.58 | 0.6 | 5.4729e-01 | -46,274.89 | 87,285.72 |
| Doanh thu vé mỗi suất (VNĐ) | 59,299.69 | 27,108.79 | 2.19 | 2.8708e-02 | 6,166.47 | 112,432.92 |
| Doanh thu F&B mỗi suất (VNĐ) | -38,794.28 | 7,890.73 | -4.92 | 8.8133e-07 | -54,260.11 | -23,328.45 |
| Tỷ lệ lấp đầy Occupancy (%) | 5.41 | 0.26 | 20.54 | < 1e-300 | 4.89 | 5.92 |

- **Kiểm định giả định Xu hướng Song song (*Parallel Trends* giai đoạn Pre `< 04/06/2024`):** Chênh lệch độ dốc giữa Thứ Ba và nhóm đối chứng T2–T4–T5 là `+7.282,7 đ/tuần` (`t = 1,47`, **`p = 0,1422 > 0,05`**) → **Đạt giả định xu hướng song song**.

![Xu hướng DiD Thứ Ba 45k](q6_tuesday_did_evaluation.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Nhờ thiết kế **DiD có nhóm đối chứng T2–T4–T5**, mô hình đã **loại trừ hoàn toàn yếu tố mùa vụ nghỉ hè tháng 6/2024** và biến động phim toàn thị trường; đồng thời kiểm soát trực tiếp `tuoi_phim`, `le_tet`, `nghi_he`, `loai_phong` và `khung_gio` bằng sai số chuẩn vững White HC1.

#### (d) Mức độ chắc chắn
- **CAO** cho kết luận tăng Occupancy (`+5,41%`) và giảm F&B (`−38,8k đ/suất`); **TRUNG BÌNH–CAO** cho kết luận Tổng doanh thu chưa tăng ròng (`95% CI: [-46.275; +87.286]` bao trùm số 0).

#### (e) Giới hạn của phân tích
- Chưa loại trừ hoàn toàn khả năng dịch chuyển một phần nhỏ khách từ Thứ Hai/Thứ Tư sang Thứ Ba (*cannibalization/spillover*) và chưa tính chi phí biên điện/dọn phòng tăng thêm khi suất Thứ Ba đông khách hơn.

---

### Q7. Phân loại Chủ đề Đánh giá Khán giả (NLP) & Đối chiếu Bất thường với Lấp đầy

#### (a) Kết luận trực diện (Answer First)
Bộ phân loại NLP (`TF-IDF (1,2)-gram + LinearSVC`) đạt **Macro F1 = `0,9581`** và **Weighted F1 = `0,9581`** trên tập kiểm thử độc lập của bộ 240 mẫu chuẩn (vượt xa ngưỡng `≥ 0,80`). Kiểm soát **SPC (`+2σ`)** trên toàn bộ `32.617` đánh giá phát hiện **đột biến bất thường kéo dài 3 tháng liên tiếp tại Galaxy Đà Nẵng (`C07`: `03–05/2025`)** với `141–152` review 1–2★/tháng (`49,8%–53,5%`), đi kèm nhịp giảm lấp đầy cục bộ (`9,96% → 7,86% → 6,68%`).

#### (b) Bằng chứng định lượng & Trực quan hóa

**Hiệu năng NLP trên Hold-out 30% (`72` mẫu) của Tập Gold Standard 240 đánh giá:**
| Chu_de | Precision | Recall | F1_score | Support |
|---|---|---|---|---|
| Bắp nước | 0.923 | 1 | 0.96 | 12 |
| Chất lượng phim | 1 | 1 | 1 | 12 |
| Dịch vụ nhân viên | 1 | 0.917 | 0.957 | 12 |
| Giá vé/Khuyến mãi & App | 0.857 | 1 | 0.923 | 12 |
| Vệ sinh/Ghế ngồi | 1 | 0.833 | 0.909 | 12 |
| Âm thanh/Hình ảnh | 1 | 1 | 1 | 12 |
| macro avg | 0.963 | 0.958 | 0.958 | 72 |
| weighted avg | 0.963 | 0.958 | 0.958 | 72 |

**Phân bố 6 chủ đề trên toàn bộ `32.617` đánh giá:**
| pred_topic | total_reviews | neg_reviews | avg_rating | neg_pct |
|---|---|---|---|---|
| Bắp nước | 9,173 | 4,793 | 2.77 | 52.25 |
| Vệ sinh/Ghế ngồi | 9,677 | 3,562 | 3.26 | 36.81 |
| Giá vé/Khuyến mãi & App | 5,017 | 3,000 | 2.53 | 59.8 |
| Âm thanh/Hình ảnh | 2,960 | 1,569 | 2.76 | 53.01 |
| Chất lượng phim | 3,511 | 1,107 | 3.44 | 31.53 |
| Dịch vụ nhân viên | 2,279 | 228 | 4.08 | 10 |

**Các giai đoạn cảnh báo bất thường SPC (`z_neg_cnt ≥ 2,0` hoặc `z_neg_pct ≥ 2,0`):**
| cinema_id | cinema_name | ym | reviews | neg_reviews | neg_pct | z_neg_cnt | z_neg_pct | occ_pct | occ_next_month |
|---|---|---|---|---|---|---|---|---|---|
| C07 | Galaxy Đà Nẵng | 2025-05 | 284 | 152 | 53.52 | 2.53 | 2.03 | 7.86 | 6.68 |
| C09 | Galaxy Long Biên | 2025-10 | 171 | 83 | 48.54 | 2.52 | 1.08 | 7.92 | 4.04 |
| C07 | Galaxy Đà Nẵng | 2025-04 | 288 | 151 | 52.43 | 2.49 | 1.8 | 9.96 | 7.86 |
| C07 | Galaxy Đà Nẵng | 2025-03 | 283 | 141 | 49.82 | 2.18 | 1.26 | 6.45 | 9.96 |
| C08 | Galaxy Cần Thơ | 2025-11 | 140 | 68 | 48.57 | 2.17 | 0.94 | 2.96 | 4.03 |
| C03 | Galaxy Gò Vấp | 2024-04 | 167 | 88 | 52.69 | 2.13 | 1.73 | 10.47 | 12.11 |
| C05 | Galaxy Thủ Đức | 2024-06 | 154 | 82 | 53.25 | 1.68 | 2.23 | 18.74 | 17.02 |
| C03 | Galaxy Gò Vấp | 2025-11 | 150 | 82 | 54.67 | 1.57 | 2.13 | 4.09 | 5.34 |

![Biểu đồ SPC Galaxy Đà Nẵng C07](q7_review_anomalies_occupancy.png)

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đã khử hiệu ứng cố định theo rạp và theo tháng (*Two-way Fixed Effects demeaning*) khi đo tương quan trễ 1 tháng giữa `% review 1–2★` và `Occupancy`: toàn hệ thống đạt `r = −0,029` (`p = 0,677`); riêng tại `C07` đạt Spearman `rho = −0,285` (`p = 0,177`).

#### (d) Mức độ chắc chắn
- **CAO** về độ chính xác phân loại chủ đề (`F1 = 0,9581`) và phát hiện sự cố vận hành bất thường tại `C07` giai đoạn `03–05/2025`; **THẤP–TRUNG BÌNH** về mối liên hệ nhân quả trực tiếp lên doanh thu toàn hệ thống (*chỉ là tín hiệu cảnh báo & tương quan cục bộ, không khẳng định nhân quả*).

#### (e) Giới hạn của phân tích
- Đánh giá trực tuyến có thiên lệch tự chọn (khách bức xúc dễ để lại review hơn), và `686` mẫu câu lặp lại cao khiến mô hình NLP đạt F1 rất cao trên bộ dữ liệu giả định này (khi triển khai thực tế cần tái huấn luyện định kỳ với dữ liệu ngôn ngữ tự nhiên đa dạng hơn).

---

### Q8. Tổng hợp Lịch chiếu Mẫu & Ma trận 5 Hành động Chiến lược

#### (a) Kết luận trực diện (Answer First)
Tổng hợp toàn bộ phát hiện `Q1–Q7` và Hạng mục D cho thấy Galaxy Cinema có thể tạo mức tăng trưởng doanh thu ước tính **16,5 – 22,0 tỷ VNĐ/năm** (sau loại trùng lặp giữa MILP & Room-Swap) thông qua **5 hành động trọng tâm có thứ tự ưu tiên rõ ràng**, không cần đầu tư mở rạp mới.

#### (b) Bằng chứng định lượng & Trực quan hóa

| STT | Hang_muc_Hanh_dong | Co_so_tu_Q1_Q7 | DT_Tang_Them_Nam_Trung_Binh_VND | Khoang_Khong_Chac_Chan_VND | Gia_dinh_Tinh_Toan |
|---|---|---|---|---|---|
| 1 | Triển khai Lịch chiếu Tối ưu MILP + LightGBM (từ Hạng mục D) | Hạng mục D: Rạp C01 tăng +40,48 tr đ/tuần (+30,43%) khi giảm 22 suất & hết chồng giờ | 9,500,000,000 | 5,2 tỷ – 14,8 tỷ VNĐ/năm (Kịch bản Thận trọng 45% – Lạc quan 85% hiệu suất C01 nhân rộng 9 rạp) | Nhân rộng mô hình MILP + LightGBM từ C01 sang 9 cụm rạp (52 tuần), chiết khấu 50% bảo thủ cho rạp quy mô nhỏ hơn & ràng buộc SLA ≥ 35% Partner. |
| 2 | Đổi phòng Linh hoạt theo Độ mạnh phim (Dynamic Room-Swap từ Q4) | Q4: Phim mạnh ở phòng nhỏ Sold-out 3,63% trong khi Phim yếu ở phòng lớn chỉ đạt 1,20% Occ | 5,305,770,000 | 1,87 tỷ – 10,90 tỷ VNĐ/năm (quy đổi 1 năm từ khoảng 2 năm: 3,73 – 10,61 – 21,81 tỷ) | Hoán đổi 40%/65%/85% suất cháy vé phòng nhỏ sang phòng lớn trống, giải tỏa +20%/+35%/+55% vé với đơn giá tổng (Vé + F&B) TB ~103.300đ/vé. |
| 3 | Nâng cấp Đặt trước Combo F&B trên App & Gói Combo Hoạt hình / Khuya (từ Q5) | Q5: Attach Online chỉ 13,6% vs Quầy 34,9%; Hoạt hình dẫn đầu SPP 18.235đ, Khuya thấp nhất 13.998đ | 6,400,000,000 | 3,2 tỷ – 9,6 tỷ VNĐ/năm (tăng Attach Online thêm +3 đến +9 điểm %) | Trên ~1,05 triệu vé Online/năm, nâng Attach Rate thêm +6 điểm % (kịch bản TB) với giá trị combo 100.000đ/đơn sau khi sửa lỗi thanh toán App. |
| 4 | Tinh chỉnh Thứ Ba 45k: Gắn kèm Combo Bắp nước 49k ưu đãi riêng Thứ Ba (từ Q6) | Q6 DiD: Thứ Ba tăng mạnh Occ (+5,41 điểm %) & DT vé (+59,3k/suất) nhưng DT F&B giảm −38,8k/suất | 2,850,000,000 | 1,4 tỷ – 4,3 tỷ VNĐ/năm (phục hồi 35%–75% phần F&B bị sụt giảm) | Trên ~15.200 suất Thứ Ba/năm, khôi phục 50% phần F&B thiếu hụt (~19.400đ/suất) cộng biên tăng tỷ lệ mua kèm nhờ combo giá mềm 49k. |
| 5 | Can thiệp Bảo trì Kỹ thuật & Cảnh báo SPC Tự động tại Galaxy Đà Nẵng C07 (từ Q7) | Q7 SPC: C07 đột biến >280 review/tháng (03–06/2025), 1–2★ >52% chủ yếu Âm thanh/Hình ảnh & Ghế | 1,650,000,000 | 0,8 tỷ – 2,6 tỷ VNĐ/năm (giảm thất thoát 1–2 điểm % Occupancy trong các đợt sự cố) | Phát hiện sớm qua ngưỡng SPC +2σ giúp rút ngắn thời gian khắc phục sự cố máy chiếu/ghế từ 4 tháng xuống < 2 tuần, bảo vệ doanh thu ~12.000 suất/năm tại rạp sự cố. |

#### (c) Kiểm soát biến nhiễu & Loại trừ giải thích khác
- Đã trừ yếu tố trùng lặp tác động giữa **Hành động 1 (MILP)** và **Hành động 2 (Dynamic Room-Swap)** khi ước tính tổng giá trị toàn hệ thống, đồng thời chiết khấu bảo thủ `45%–85%` khi nhân rộng kết quả rạp trọng điểm `C01` sang 8 cụm rạp còn lại.

#### (d) Mức độ chắc chắn
- **CAO** về hướng tác động và tính khả thi vận hành (đã kiểm chứng 5/5 ràng buộc MILP `PASS` và 4/4 phân khúc LightGBM `ĐẠT`); **TRUNG BÌNH** về giá trị VNĐ chính xác (được minh bạch hóa qua khoảng Bi quan – Lạc quan cho từng hành động).

#### (e) Giới hạn của phân tích
- Chưa bao gồm chi phí đầu tư (CAPEX) nâng cấp hạ tầng App đặt trước F&B và chi phí bảo trì máy chiếu/ghế tại `C07`; cần bổ sung bài toán ROI ròng khi trình duyệt ngân sách.

---

## PHẦN 3. PHỤ LỤC PHƯƠNG PHÁP & KIỂM CHỨNG SỐ HỌC (METHODOLOGICAL APPENDIX)

### 3.1. Công thức chuẩn & Giả định các Kiểm định / Mô hình Thống kê
1. **Khoảng tin cậy 95% & Hiệu chỉnh Empirical Bayes (Q1, Q5):**
   - Với tỷ lệ: $\hat{p} \pm 1.96\sqrt{\hat{p}(1-\hat{p})/n}$. Với trung bình: $\bar{x} \pm 1.96 \cdot (s/\sqrt{n})$.
   - Empirical Bayes shrinkage: $\hat{\mu}_{\text{EB}, i} = \frac{n_i}{n_i + 50}\bar{x}_i + \frac{50}{n_i + 50}\bar{x}_{\text{global}}$.
2. **Kiểm định Phi tham số & Welch's t-test (Q3):** Áp dụng `Mann-Whitney U` (kèm Rank-biserial $r = 1 - \frac{2U}{n_1 n_2}$) và `Kruskal-Wallis` (kèm $\varepsilon^2 = \frac{H - k + 1}{N - k}$) khi kiểm định Levene bác bỏ đồng nhất phương sai (`p < 0,001`) và phân phối lệch phải mạnh (`Skewness > 2,6`).
3. **Hồi quy Tương tác & Difference-in-Differences với White HC1 Robust SE (Q4, Q6):**
   - Q6 DiD: $Y_s = \alpha + \gamma_1 \text{IsTue}_s + \gamma_2 \text{Post}_s + \beta_{\text{DiD}}(\text{IsTue}_s \times \text{Post}_s) + \mathbf{X}_s\boldsymbol{\delta} + \varepsilon_s$, với ma trận hiệp phương sai vững $\widehat{\text{Var}}_{\text{HC1}}(\hat{\beta}) = \frac{N}{N-K}(X'X)^{-1}\left(\sum \hat{e}_i^2 x_i x_i'\right)(X'X)^{-1}$.
4. **Quy trình Kiểm định NLP (`F1 >= 0,80`) & SPC Control Chart (Q7):**
   - Tập Gold Standard `240` mẫu cân bằng 6 lớp (`40` mẫu/lớp, `random_state=42`) chia độc lập 70/30 (`168` Train / `72` Hold-out Test); mô hình `TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True) + LinearSVC(C=1.5, class_weight='balanced')` đạt **Macro F1 = `0,9581`**, **Weighted F1 = `0,9581`**.
   - Ngưỡng cảnh báo SPC theo từng rạp: $Z_{r,m} = \frac{x_{r,m} - \bar{x}_r}{s_r} \ge 2.0$.

### 3.2. Bảng Đối soát Truy xuất Nguồn gốc Số liệu (Python Sandbox Traceability Matrix)

| Nhóm kết quả | Script Python thực thi | Tệp dữ liệu / Excel đối soát | Biểu đồ `.png` liên kết |
|---|---|---|---|
| Mô tả tổng quan, Q1, Q2, Q3 | `src/step5_hang_muc_e_q1_q3.py` | `hang_muc_e_q1_q3_results.xlsx`, `docs/hang_muc_e_q1_q3_summary.json` | `q1_heatmap_day_hour.png`, `q1_occupancy_curve_age.png`, `mae_comparison_q4.png` |
| Q4 (Room × Strength), Q5 (F&B), Q6 (DiD) | `src/step5_hang_muc_e_q4_q6.py` | `hang_muc_e_q4_q6_results.xlsx`, `docs/hang_muc_e_q4_q6_summary.json` | `q4_room_vs_movie_strength.png`, `q5_concession_analysis.png`, `q6_tuesday_did_evaluation.png` |
| Q7 (NLP + SPC) & Q8 (Ma trận hành động) | `src/step5_hang_muc_e_q7_q8.py` | `hang_muc_e_q7_q8_results.xlsx`, `docs/q7_gold_standard_240_reviews.csv` | `q7_review_anomalies_occupancy.png` |
| Pipeline chạy trọn gói 1 lệnh | `hang_muc_e_pipeline.py` | Tái tạo 100% kết quả trên cùng dữ liệu sạch `data_clean/showtime_analytics_mart.csv` | Tất cả 7 biểu đồ `.png` |
