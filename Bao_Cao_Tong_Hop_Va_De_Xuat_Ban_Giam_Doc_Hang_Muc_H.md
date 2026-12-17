# BÁO CÁO TỔNG HỢP & ĐỀ XUẤT HÀNH ĐỘNG TRÌNH BAN GIÁM ĐỐC (HẠNG MỤC H)
**Mã hồ sơ dự án:** `GLX-OPS-DA-08` — Tối ưu Vận hành Cụm rạp bằng Dữ liệu, BI & AI Agent  
**Phạm vi dữ liệu kiểm chứng:** 9 cụm rạp (`C01–C09`), 46 phòng chiếu, 237 phim, giai đoạn `2024–2025` (`219.017` suất sạch, `3.879.198` vé, `32.617` đánh giá)  
**Người nhận:** Ban Giám đốc & Giám đốc Khối Vận hành Cụm rạp | **Ngày phát hành:** `16/12/2026`

> **Lưu ý bối cảnh dự án:** Toàn bộ số liệu định lượng trong báo cáo được trích xuất 100% từ Python Deterministic Sandbox trên bộ dữ liệu mô phỏng học tập `GLX-OPS-DA-08` (không đại diện cho số liệu kinh doanh thực tế của Galaxy Cinema).

---

## PHẦN 1: TÓM TẮT DÀNH CHO BAN GIÁM ĐỐC (EXECUTIVE SUMMARY — KIM TỰ THÁP MINTO)

### 1.1. Kết luận Điều hành (Answer First)
Triển khai đồng bộ nền tảng **Dự báo Lấp đầy LightGBM + Tối ưu Lịch chiếu MILP + Dashboard BI + AI Agent 2 tầng** trên 9 cụm rạp (`C01–C09`) mang lại **3 giá trị cốt lõi đã được kiểm chứng định lượng**:
1. **Tăng trưởng Doanh thu & Lấp đầy:** Danh mục 05 hành động ưu tiên ước tạo ra **+12,85 tỷ đến +19,28 tỷ VNĐ/năm** doanh thu tăng thêm (sau khi chiết khấu `25%–50%` trùng lặp giữa các sáng kiến), tương đương **+6,8% đến +10,1%** tổng doanh thu trực tiếp bình quân năm (`190,05 tỷ VNĐ/năm`). Riêng tối ưu lịch tuần thử nghiệm tại `C01` giúp tăng **+30,43% doanh thu vé** (`+40,48 triệu/tuần`) và **+2,00 điểm % lấp đầy** (`4,78% → 6,78%`) dù cắt giảm `8,03%` số suất chiếu.
2. **Tiết kiệm Thời gian Lập lịch & Tra cứu:** Tự động hóa dự báo trước 7 ngày (`MAE = 4,151%`, giảm `46,94%` sai số so với cách làm truyền thống) kết hợp MILP giúp rút ngắn thời gian lập lịch tuần thủ công từ **6–8 giờ xuống còn < 1,5 giờ/tuần (~75% thời gian)**; Dashboard BI & AI Agent (`30/30` câu kiểm thử, `0%` bịa số) giúp quản lý rạp tìm ra phòng/khung giờ yếu nhất trong **dưới 2 phút**.
3. **Kiểm soát Rủi ro Vận hành & Chất lượng Dịch vụ:** Hệ thống tự động chặn sai lệch dữ liệu nguồn (`1.401` dòng F&B sai đơn vị ×1.000, `5.000` vé trùng) và phát hiện sớm bất thường kỹ thuật qua kiểm soát thống kê **SPC `+2σ`** trên đánh giá NLP (`Macro F1 = 0,9581`), giúp rút ngắn thời gian xử lý sự cố thiết bị (như đợt máy chiếu/âm thanh tại `C07` kéo dài 3–4 tháng) xuống **dưới 2 tuần**.

### 1.2. Tóm tắt 05 Đề xuất Ưu tiên & Hiệu quả Hoàn vốn (ROI)

| Hạng | Đề xuất Hành động Ưu tiên | Cơ sở Bằng chứng (Hạng mục D–E) | Doanh thu tăng thêm TB/năm (Khoảng tin cậy) | Chủ trì (Owner) |
| :---: | :--- | :--- | :---: | :--- |
| **P1** | Triển khai Lịch chiếu Tối ưu **MILP + LightGBM T−7** | `C01` tăng `+30,43%` DT vé (`+40,48 tr/tuần`), giảm 22 suất, đạt 5/5 SLA | **9,50 tỷ VNĐ**<br>*(5,2 – 14,8 tỷ)* | Đội Lập lịch & DA |
| **P2** | **Đổi phòng Linh hoạt** theo Độ mạnh phim (Dynamic Room-Swap) | Q4: Phim mạnh phòng nhỏ hết vé `3,63%`; phim yếu phòng lớn Occ `1,20%` | **5,31 tỷ VNĐ**<br>*(1,87 – 10,90 tỷ)* | Đội Lập lịch & Quản lý Rạp |
| **P3** | Đẩy **Pre-order Combo F&B trên App/Web** & Combo Hoạt hình/Khuya | Q5: Attach Online chỉ `13,6%` vs Quầy `34,9%`; Hoạt hình SPP `18.235 đ` | **6,40 tỷ VNĐ**<br>*(3,2 – 9,6 tỷ)* | Marketing, F&B & IT App |
| **P4** | Tinh chỉnh **Thứ Ba 45k**: Ghép **Combo Bắp nước 49k** riêng Thứ Ba | Q6 DiD: Occ `+5,41 đpt`, DT vé `+59,3k` nhưng F&B giảm `−38,8k` (`p=0,547` ròng) | **2,85 tỷ VNĐ**<br>*(1,4 – 4,3 tỷ)* | Giám đốc Thương mại & F&B |
| **P5** | Bảo trì Kỹ thuật Chủ động theo **Cảnh báo SPC `+2σ` từ NLP Review** | Q7: `C07` đột biến `141–152` review 1–2★/tháng (`53,52%`), 47,1% Âm thanh/Hình ảnh | **1,65 tỷ VNĐ**<br>*(0,8 – 2,6 tỷ)* | Bộ phận Kỹ thuật & QL Rạp |
| — | **TỔNG DANH MỤC RÒNG (đã chiết khấu trùng lặp P1–P2 còn 50%–75%)** | *(Tổng cộng dồn thô chưa chiết khấu: 25,71 tỷ VNĐ/năm)* | **12,85 – 19,28 tỷ VNĐ/năm** | **Ban Giám đốc Vận hành** |

- **Tổng Chi phí đầu tư & vận hành Năm 1:** Thiết lập ban đầu (CapEx 1 lần) **`120 triệu VNĐ`** + Chi phí vận hành hàng tháng (OpEx) **`13,10 triệu VNĐ/tháng`** (`157,2 triệu/năm`) = **`277,2 triệu VNĐ`**.
- **Hiệu quả hoàn vốn (ROI) ở kịch bản bảo thủ nhất (`12,85 tỷ` doanh thu tăng thêm/năm):** Ngay cả khi tính thận trọng theo biên lợi nhuận gộp ngành rạp `40%` (`5,14 tỷ` lợi nhuận gộp tăng thêm/năm), hệ thống **hoàn vốn đầu tư trong < 1 tháng (~0,3 tháng)** và đạt **ROI lợi nhuận gộp Năm 1 > 1.750%** (ROI doanh thu ròng > 4.500%).

---

## PHẦN 2: DANH MỤC 05 ĐỀ XUẤT HÀNH ĐỘNG ƯU TIÊN (P1 → P5)

### Đề xuất P1 — Vận hành Quy trình Lập lịch Chiếu Tuần bằng Dự báo LightGBM (T−7) & Tối ưu MILP
1. **Vấn đề phát hiện:** Lịch chiếu hiện tại xếp theo kinh nghiệm thủ công gây phân bổ thừa suất thấp điểm (`20.232` suất = `9,24%` bán `0` vé trong 2 năm) và xảy ra `26.172` cặp suất chồng lấn giờ chiếu do khung lưới cố định 135 phút ngắn hơn thời lượng phim 140–155 phút.
2. **Bằng chứng định lượng (Hạng mục D & Q1, Q2):** Mô hình LightGBM dự báo trước 7 ngày trên tập kiểm tra độc lập Q4/2025 (`27.495` suất) đạt **MAE = 4,151%** (giảm **46,94%** sai số so với Baseline `7,823%`; nhóm phim có lịch sử chỉ còn **2,689%**). Thử nghiệm MILP trên tuần `10–16/11/2025` tại `C01` cắt giảm `274 → 252` suất (`-8,03%`), đạt **5/5 ràng buộc SLA** (`0` chồng giờ, dọn phòng tối thiểu `25 phút ≥ 20 phút`, đối tác MHL `40,48% ≥ 35%`), nhưng tăng vé dự báo **+31,04%** (`1.715,5 → 2.248,0` vé) và doanh thu vé **+40,48 triệu VNĐ/tuần (+30,43%)**.
3. **Hành động cụ thể cần triển khai:** Chuẩn hóa quy trình Thứ Hai (`T−7`) chạy tự động đường ống `LightGBM + MILP` để xuất lịch đề xuất tuần; Đội Lập lịch chỉ rà soát các suất phim mới tuần đầu (`MAE 7,890%`) trước khi ban hành.
4. **Người / Bộ phận chịu trách nhiệm chính (Owner):** Trưởng nhóm Lập lịch Chiếu phim (Scheduling Lead) phối hợp Chuyên viên Phân tích Dữ liệu (DA).
5. **Chỉ số đo lường thành công (KPI mục tiêu):** Tăng tỷ lệ lấp đầy trung bình **+1,5 đến +2,5 điểm %**; giảm tỷ lệ suất `0` vé từ `9,24%` xuống **< 5,0%**; **0%** suất chồng giờ; giảm thời gian lập lịch tuần **≥ 60%**.
6. **Cách kiểm chứng tác động thực tế (Pilot / A/B Test):** Chạy **Pilot 4 tuần** theo thiết kế đối chứng: áp dụng lịch MILP tại **3 cụm rạp thử nghiệm** (`C01`, `C02`, `C09`), giữ nguyên lịch thủ công tại **3 cụm rạp đối chứng tương đồng** (`C03`, `C04`, `C05`), đo chênh lệch doanh thu/suất bằng phương pháp Difference-in-Differences (DiD) trước khi nhân rộng ra đủ 9 rạp.
7. **Ước tính tác động tài chính:** **9,50 tỷ VNĐ/năm** *(khoảng tin cậy: **5,2 tỷ – 14,8 tỷ VNĐ/năm**; giả định nhân rộng sang 9 rạp × 52 tuần với hệ số chiết khấu bảo thủ 45%–85% so với mức tăng của `C01` để phản ánh quy mô phòng nhỏ hơn ở các rạp tỉnh)*.

---

### Đề xuất P2 — Cơ chế Đổi phòng Linh hoạt theo Độ mạnh Phim (Dynamic Room-Swap)
1. **Vấn đề phát hiện:** Phân bổ quy mô phòng đang bị ngược pha với sức hút phim: phim yếu bị giữ quá lâu ở phòng Màn hình lớn gây lãng phí ghế nghiêm trọng, trong khi phim ăn khách bị kẹt ở phòng nhỏ gây mất doanh thu vì bán hết vé (Censored Demand).
2. **Bằng chứng định lượng (Q4 Hạng mục E & Hạng mục D):** Toàn hệ thống `2024–2025`, phòng Màn hình lớn có lấp đầy chỉ **4,06%** so với phòng nhỏ `2D/3D` **14,20%** (`-10,14 đpt`). Sau khi phân tầng độ mạnh phim: **phim yếu (Bottom 33%)** ở phòng lớn chỉ đạt **1,09%–1,20%** lấp đầy, trong khi **phim mạnh (Top 33%)** ở phòng nhỏ có tỷ lệ bán hết vé tới **3,63%**. Ước lượng nhu cầu bị cắt trên tập Train (`< Q4/2025`) cho thấy `4.007` suất hết vé đã làm mất **47.459,6 vé**.
3. **Hành động cụ thể cần triển khai:** Thiết lập quy tắc "Đổi phòng giữa tuần" vào sáng Thứ Năm dựa trên tốc độ đặt trước `T−2`: tự động chuyển phim có tốc độ bán sớm vượt `70%` sức chứa phòng nhỏ lên phòng Màn hình lớn trống, đồng thời hạ phim tuổi `> 14 ngày` (lấp đầy `< 5%`) về phòng `2D` nhỏ nhất (110 ghế), vẫn đảm bảo trần tối thiểu `35%` suất MHL cho phim đối tác.
4. **Người / Bộ phận chịu trách nhiệm chính (Owner):** Đội Lập lịch Chiếu phim & Quản lý từng Rạp.
5. **Chỉ số đo lường thành công (KPI mục tiêu):** Giảm tỷ lệ suất bán hết vé bị chặn cầu ở phòng nhỏ từ `3,63%` xuống **< 1,5%**; nâng tỷ lệ lấp đầy phòng Màn hình lớn từ `4,06%` lên **≥ 7,5%**.
6. **Cách kiểm chứng tác động thực tế (Pilot):** Thử nghiệm **A/B theo cặp suất giờ vàng Thứ Sáu – Chủ Nhật** trong **3 tuần** tại `C01` và `C07` (so sánh nhóm suất được nâng phòng với nhóm suất tương đương giữ nguyên phòng), đo số vé thực bán vượt trần sức chứa phòng nhỏ cũ.
7. **Ước tính tác động tài chính:** **5,31 tỷ VNĐ/năm** *(khoảng tin cậy: **1,87 tỷ – 10,90 tỷ VNĐ/năm**, quy đổi 1 năm từ khoảng 2 năm `3,73 – 10,61 – 21,81 tỷ VNĐ` của Q4; giả định hoán đổi thành công `40%/65%/85%` suất cháy vé với đơn giá tổng vé + F&B bình quân `103.300 đ/vé`)*.

---

### Đề xuất P3 — Tối ưu Bán chéo Bắp nước Trực tuyến (App/Web Pre-order) & Gói Combo theo Thể loại/Khung giờ
1. **Vấn đề phát hiện:** Kênh bán vé trực tuyến (App, Website, Ví điện tử) đang bỏ lỡ nguồn doanh thu biên lợi nhuận cao nhất của rạp (bắp nước F&B) do trải nghiệm chọn combo kém hấp dẫn và tỷ lệ khách mua kèm rất thấp so với tại quầy.
2. **Bằng chứng định lượng (Q5 Hạng mục E):** Tỷ lệ mua kèm bắp nước (Attach Rate) tại **Quầy đạt 34,90%** (`SPP = 23.189 đ/vé`), cao gấp **~2,5 lần** so với kênh **Online (`13,61%–13,67%`, `SPP ~9.040 đ/vé`)**. Theo phân khúc, thể loại **Hoạt hình** chi tiêu F&B cao nhất (`SPP = 18.235 đ/vé`), trong khi khung **Khuya** thấp nhất (`13.998 đ/vé`).
3. **Hành động cụ thể cần triển khai:** (a) Đưa nút **"Thêm Combo Tiết kiệm 12% + Nhận làn ưu tiên không xếp hàng"** ngay màn hình chọn ghế trên App/Web; (b) Tự động gợi ý **Combo Gia đình (2 bắp + 3 nước)** khi khách đặt vé phim *Hoạt hình* hoặc đơn `≥ 3` vé; (c) Ra mắt **Combo Mini Khuya (39.000đ)** cho suất sau 22h.
4. **Người / Bộ phận chịu trách nhiệm chính (Owner):** Bộ phận Marketing & F&B phối hợp Đội Sản phẩm số (App/Web).
5. **Chỉ số đo lường thành công (KPI mục tiêu):** Nâng Attach Rate kênh Online từ `13,6%` lên **≥ 19,6% (`+6 điểm %`)**; nâng `SPP` trung bình kênh Online từ `~9.040 đ` lên **≥ 13.500 đ/vé**.
6. **Cách kiểm chứng tác động thực tế (A/B Test):** Chạy **A/B Testing 50/50 trên App Galaxy Cinema trong 3 tuần** (nhóm Treatment thấy giao diện 1-click Pre-order + ưu đãi 12%, nhóm Control giữ giao diện cũ), đo trực tiếp chênh lệch Attach Rate và giá trị đơn F&B trung bình.
7. **Ước tính tác động tài chính:** **6,40 tỷ VNĐ/năm** *(khoảng tin cậy: **3,2 tỷ – 9,6 tỷ VNĐ/năm**; tính trên `~1,05 triệu` vé Online/năm, nâng Attach Rate thêm `+3 / +6 / +9 điểm %` với giá trị combo bình quân `100.000 đ/đơn`)*.

---

### Đề xuất P4 — Tinh chỉnh Chương trình Vé 45k Thứ Ba bằng Gói Combo Bắp nước 49k Độc quyền
1. **Vấn đề phát hiện:** Chính sách đồng giá vé 45.000đ ngày Thứ Ba (từ 04/06/2024) kéo khách đến rạp rất tốt nhưng chưa chứng minh được hiệu quả tăng tổng doanh thu ròng/suất do bị ăn mòn doanh thu bắp nước.
2. **Bằng chứng định lượng (Q6 DiD HC1 Hạng mục E):** Kiểm định Difference-in-Differences (Parallel Trends tiền can thiệp đạt `p = 0,1422`) cho thấy sau 04/06/2024, Thứ Ba tăng mạnh **+5,41 điểm % lấp đầy** (`p < 1e-300`) và tăng **+59.300 đ/suất doanh thu vé** (`p = 0,0287`), nhưng **doanh thu bắp nước/suất giảm −38.794 đ** (`p = 8,81e-7`) → **Tổng doanh thu/suất chỉ tăng +20.505 đ (`p = 0,5473`, không có ý nghĩa thống kê)**.
3. **Hành động cụ thể cần triển khai:** Duy trì giá vé 45k ngày Thứ Ba để giữ tệp HSSV & lấp đầy ngày thấp điểm, đồng thời tung **Gói "Thứ Ba Trọn Vẹn 94k" (Vé 45k + Combo Bắp nước 49k)** mặc định chọn sẵn trên App/Quầy (tiết kiệm 25k so với mua lẻ) nhằm phục hồi chi tiêu F&B của tệp khách nhạy cảm giá.
4. **Người / Bộ phận chịu trách nhiệm chính (Owner):** Giám đốc Thương mại & Trưởng bộ phận F&B.
5. **Chỉ số đo lường thành công (KPI mục tiêu):** Khôi phục ít nhất **50% phần doanh thu F&B bị sụt giảm** (`+19.400 đ/suất` ngày Thứ Ba); đưa hiệu ứng ròng Tổng doanh thu/suất ngày Thứ Ba lên mức tăng có ý nghĩa thống kê (`p < 0,05`, tối thiểu `+40.000 đ/suất`).
6. **Cách kiểm chứng tác động thực tế (Pilot):** Chạy **Pilot 4 ngày Thứ Ba liên tiếp (4 tuần)** tại **4 cụm rạp** (`C01`, `C02`, `C06`, `C07`), đối chiếu DiD với 5 cụm rạp còn lại không chạy gói 94k trong cùng 4 tuần.
7. **Ước tính tác động tài chính:** **2,85 tỷ VNĐ/năm** *(khoảng tin cậy: **1,4 tỷ – 4,3 tỷ VNĐ/năm**; tính trên `~15.200` suất Thứ Ba/năm của 9 rạp, phục hồi `35% / 50% / 75%` mức sụt giảm F&B kết hợp tăng Attach Rate)*.

---

### Đề xuất P5 — Triển khai Hệ thống Cảnh báo Sự cố Kỹ thuật Tự động (NLP + SPC `+2σ`) & Quy trình Bảo trì Swimlane
1. **Vấn đề phát hiện:** Sự cố chất lượng âm thanh, máy chiếu và ghế ngồi bị phản ánh dày đặc trên đánh giá trực tuyến trong nhiều tháng liên tiếp nhưng không được phát hiện sớm để khoanh vùng sửa chữa kịp thời.
2. **Bằng chứng định lượng (Q7 Hạng mục E):** Mô hình NLP (`TF-IDF + LinearSVC`, **Macro F1 = 0,9581**) kết hợp biểu đồ kiểm soát SPC `+2σ` phát hiện **Galaxy Đà Nẵng (`C07`)** có 3 tháng bất thường liên tiếp (`03–05/2025`): review 1–2★ tăng vọt từ `52` (`02/2025`) lên **`141 → 151 → 152` lượt/tháng** (đỉnh **53,52%**, `Z = +2,53σ`), trong đó chủ đề *Âm thanh/Hình ảnh* tăng gấp **12,5 lần** (`11 → 137–139` lượt/tháng). Tương quan trễ toàn cụm (`r = −0,029, p = 0,677`) xác nhận đây là tín hiệu cảnh báo sự cố cục bộ tại rạp, cần hành động bảo trì tại chỗ.
3. **Hành động cụ thể cần triển khai:** Bật cảnh báo tự động hàng tuần trên Dashboard BI (`localhost:8501`) & AI Agent (`localhost:8502`) khi bất kỳ rạp nào có tỷ lệ review 1–2★ kỹ thuật vượt `+2σ` hoặc tăng `≥ 2×` so với trung bình 4 tuần; kích hoạt ngay quy trình **4 làn bơi Swimlane** (Quản lý rạp xác minh trong 24h → Kỹ thuật bảo trì trong 48h → Đội Lập lịch tạm điều chuyển suất sang phòng dự phòng).
4. **Người / Bộ phận chịu trách nhiệm chính (Owner):** Trưởng bộ phận Kỹ thuật Cụm rạp & Quản lý từng Rạp.
5. **Chỉ số đo lường thành công (KPI mục tiêu):** Rút ngắn thời gian phát hiện & khắc phục sự cố thiết bị từ **3–4 tháng xuống < 14 ngày**; giữ tỷ lệ review 1–2★ kỹ thuật dưới ngưỡng `+2σ` (`< 25%` tổng review tháng); kéo điểm đánh giá trung bình các rạp có sự cố trở lại **≥ 3,5/5★**.
6. **Cách kiểm chứng tác động thực tế (Pilot):** Triển khai trước **4 tuần tại Galaxy Đà Nẵng (`C07`)** và 1 rạp lớn TP.HCM (`C01`), đo thời gian phản hồi trung bình (MTTR — Mean Time To Repair) từ lúc xuất cảnh báo đến khi đóng phiếu nghiệm thu và so sánh tỷ lệ 1–2★ trước/sau can thiệp 14 ngày.
7. **Ước tính tác động tài chính:** **1,65 tỷ VNĐ/năm** *(khoảng tin cậy: **0,8 tỷ – 2,6 tỷ VNĐ/năm**; giả định rút ngắn thời gian sự cố giúp bảo vệ tránh thất thoát `1–2 điểm %` lấp đầy trên `~12.000` suất/năm tại các rạp phát sinh sự cố kỹ thuật)*.

---

## PHẦN 3: DỰ TOÁN CHI PHÍ VẬN HÀNH HÀNG THÁNG & QUẢN TRỊ RỦI RO

### 3.1. Dự toán Chi phí Vận hành Hệ thống Hàng tháng (OpEx — Quy mô 9 Cụm rạp, 46 Phòng)

*Giả định lưu lượng vận hành chuẩn: `~2.100` suất chiếu/tuần (`~9.100` suất/tháng), `~1.500` đánh giá khán giả mới/tháng, và `~40` lượt hỏi AI Agent/ngày (`1.200` lượt/tháng từ Quản lý vùng, 9 Quản lý rạp & Đội Lập lịch).*

| Cấu phần chi phí | Hạng mục chi tiết & Cơ chế tối ưu chi phí | Định mức / Khối lượng | Chi phí (VNĐ/tháng) | Tỷ trọng |
| :--- | :--- | :--- | ---: | :---: |
| **1. Chi phí API AI / LLM** | • **AI Agent (1.200 câu/tháng):** Áp dụng **Intent Router + Local Deterministic Synthesizer + Caching** xử lý tại chỗ `~70%` câu tra cứu định kỳ (`0 đ`); `30%` câu diễn giải nâng cao (`360` gọi API + biên dự phòng `10M` token/tháng bằng `GPT-4o-mini` / `Gemini Flash`).<br>• **Phân loại NLP 1.500 review/tháng:** Chạy `scikit-learn TF-IDF + LinearSVC` tại chỗ (`0 đ` token), chỉ dùng LLM tóm tắt điều hành cuối tháng. | `~10M` tokens/tháng (đã gồm biên dự phòng) | **500.000** | 3,8% |
| **2. Chi phí Hạ tầng Cloud / Máy chủ** | • **Compute VM** (`4 vCPU, 16 GB RAM`, vùng Singapore/VN): chạy song song Dashboard BI Streamlit (`8501`), AI Agent (`8502`) và tác vụ định kỳ hàng tuần `LightGBM + MILP` (`~2.200.000 đ`).<br>• **Object Storage (100 GB) + Sao lưu tự động + Domain/SSL/Giám sát** (`~800.000 đ`). | 1 VM Cloud + Storage 100GB (chạy 24/7) | **3.000.000** | 22,9% |
| **3. Chi phí Công sức Con người (Human-in-the-loop)** | • **Chuyên viên DA (`16 giờ/tháng × 250.000 đ/h`):** Kiểm tra trôi mô hình (model drift), đối soát 5 KPI, cập nhật quy tắc làm sạch (`4.000.000 đ`).<br>• **9 Quản lý Rạp (`9 × 2 giờ/tháng × 200.000 đ/h`):** Xác minh cảnh báo SPC, phản hồi lịch đề xuất (`3.600.000 đ`).<br>• **Kỹ thuật viên IT (`8 giờ/tháng × 250.000 đ/h`):** Giám sát đường ống dữ liệu POS/App, sao lưu (`2.000.000 đ`). | **42 giờ công/tháng** (toàn chuỗi 9 rạp) | **9.600.000** | 73,3% |
| **TỔNG CHI PHÍ VẬN HÀNH (OpEx)** | **Tổng chi phí duy trì toàn hệ thống BI + ML + MILP + AI Agent** | **9 cụm rạp / 46 phòng** | **13.100.000** | **100,0%** |

> **Nhận xét quản trị chi phí:** Chi phí vận hành hàng năm chỉ **`157,2 triệu VNĐ/năm`** — chưa đến **0,09%** tổng doanh thu trực tiếp hiện tại (`190,05 tỷ/năm`) và chỉ bằng **1,2%** giá trị tăng thêm ở kịch bản bảo thủ nhất (`12,85 tỷ/năm`). Nhờ kiến trúc **Local Deterministic Synthesizer + TF-IDF cục bộ**, chi phí API AI chiếm chưa tới `4%` tổng OpEx, loại bỏ hoàn toàn rủi ro đội chi phí token khi mở rộng quy mô.

---

### 3.2. Ma trận Rủi ro Vận hành & Phương án Giảm thiểu

| Mã rủi ro | Nhóm rủi ro vận hành | Mức độ (Xác suất × Tác động) | Dấu hiệu nhận biết sớm | Phương án Giảm thiểu & Chốt chặn Kiểm soát |
| :---: | :--- | :---: | :--- | :--- |
| **RSK-01** | **Dữ liệu nguồn POS / App thay đổi cấu trúc hoặc lỗi đơn vị** (như lỗi F&B ×1.000 từng gặp) | **Cao** | Pre-ingestion Gate báo thiếu cột, tỷ lệ `null` tăng đột biến `> 5%`, hoặc tổng doanh thu lệch `> 3σ`. | Khóa cứng **Cổng kiểm tra Schema tự động** trước khi nạp; tự động cách ly bản ghi lỗi vào `Data Defect Log` và gửi cảnh báo IT (Sơ đồ 1), không cho đẩy dữ liệu lỗi lên Dashboard/Agent. |
| **RSK-02** | **Mô hình dự báo giảm độ chính xác với phim bom tấn ngoại lệ / tuần mở màn** | **Trung bình – Cao** | `MAE` phim mới tuần đầu (`tuoi_phim ≤ 7`) vượt ngưỡng `10%` (hiện là `7,890%`) hoặc xuất hiện bom tấn Tết đột biến. | Luôn kích hoạt **Cổng duyệt Human-in-the-loop** của Đội Lập lịch đối với phim mới tuần đầu (Sơ đồ 2); huấn luyện lại LightGBM hàng quý theo cơ chế trượt (Rolling Retraining) và cập nhật nhanh vé đặt trước `T−2` để điều chỉnh giữa tuần. |
| **RSK-03** | **Nhân viên phụ thuộc quá mức vào AI (Automation Bias) hoặc ngại thay đổi quy trình** | **Trung bình** | Đội Lập lịch bấm duyệt 100% lịch máy mà không kiểm tra sự kiện địa phương; hoặc Quản lý rạp tiếp tục tự tính Excel riêng. | Quy định rõ AI chỉ đóng vai trò **đề xuất hỗ trợ quyết định**, quyền phê duyệt cuối luôn thuộc con người; tổ chức đào tạo thực hành 30 phút/rạp, chứng minh hiệu quả qua **Pilot 3–4 tuần** trước khi áp dụng rộng rãi. |
| **RSK-04** | **Rủi ro bảo mật dữ liệu cá nhân (PII) & ảo giác số liệu khi nhân rộng AI Agent** | **Thấp (đã kiểm soát)** | Người dùng hỏi thông tin cá nhân thành viên, hợp đồng mật, hoặc câu trả lời thiếu trích dẫn. | Duy trì tuyệt đối **Kiến trúc 2 tầng Read-Only** (`members.csv` nằm ngoài whitelist), chốt chặn Guardrail `DENY-01..06`, bắt buộc mục **[Bằng chứng dữ liệu]** và chạy hồi quy định kỳ bộ kiểm thử **30 câu chuẩn** mỗi khi cập nhật mã nguồn. |
| **RSK-05** | **Vi phạm cam kết SLA với Nhà phát hành khi tối ưu tự động** | **Trung bình** | Tỷ lệ suất phòng Màn hình lớn dành cho phim đối tác tụt dưới `35%` hoặc phim mới bị cắt xuống `0` suất/ngày. | Mã hóa cam kết SLA thành **ràng buộc cứng (Hard Constraints)** ngay trong bộ giải `scipy.optimize.milp` (kiểm tra tự động 5/5 trạng thái `PASS` trước khi xuất bảng lịch). |
