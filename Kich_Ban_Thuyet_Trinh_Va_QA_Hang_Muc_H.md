# KỊCH BẢN THUYẾT TRÌNH 15 PHÚT & NGÂN HÀNG 10 CÂU HỎI PHẢN BIỆN (HẠNG MỤC H)
**Mã hồ sơ dự án:** `GLX-OPS-DA-08` — Galaxy Cinema Operations Analytics & AI Agent  
**Bộ Slide đi kèm:** `slide_trinh_bay_du_an.html` (chạy trực tiếp tại `http://localhost:8088/slide_trinh_bay_du_an.html`)  
**Tổng thời lượng bảo vệ:** **15 phút trình bày** (12 Slide) + **10 phút Hỏi – Đáp & Phản biện**

---

## PHẦN 1: PHÂN BỔ THỜI GIAN TỪNG PHÚT CHO ĐỘI NGŨ (15 PHÚT — 4 THÀNH VIÊN)

*(Ghi chú: Nếu nhóm có 3 thành viên, ghép vai Thành viên 3 & Thành viên 4 cho phần Demo & Tài chính.)*

| Mốc thời gian | Slide | Người trình bày | Trọng tâm thuyết minh & Thao tác trực tiếp |
| :---: | :---: | :--- | :--- |
| **00:00 – 01:00** | **Slide 1** | **TV1 — Lead DA** | Chào Ban Giám đốc/Hội đồng; giới thiệu bối cảnh 9 cụm rạp (`C01–C09`), `4,97` triệu dòng dữ liệu `2024–2025` và mục tiêu bài toán. |
| **01:00 – 02:30** | **Slide 2** | **TV1 — Lead DA** | **Đi thẳng vào kết luận (Minto Pyramid):** Nêu 3 con số lớn nhất (`+12,85–19,28 tỷ/năm`, giảm `~75%` thời gian lập lịch, OpEx `13,1 triệu/tháng`, hoàn vốn `< 1 tháng`) và điểm nhanh 5 đề xuất `P1–P5`. |
| **02:30 – 03:45** | **Slide 3** | **TV1 — Lead DA** | Nêu 4 điểm nghẽn có bằng chứng: `9,24%` suất `0` vé & `26.172` cặp chồng giờ; Attach Online `13,6%` vs Quầy `34,9%`; sự cố `C07` kéo dài 3 tháng; và lỗi dữ liệu thô (`1.401` F&B `×1000`, `5.000` vé trùng). |
| **03:45 – 05:00** | **Slide 4** | **TV2 — ML & Opt** | Bấm phóng to **Sơ đồ 1**: giải thích vì sao dùng DuckDB/Python thay Excel (`3,88M` vé vượt trần `1,04M` dòng), cổng tiền xử lý BG3 và luồng tách kho sạch Read-Only. |
| **05:00 – 06:30** | **Slide 5** | **TV2 — ML & Opt** | Trình bày chia tập nghiêm ngặt `Train < Q4/2025` vs `Hold-out Q4/2025`, cách hiệu chỉnh `47.459,6` vé bị cắt (Right-Censoring), và bảng kết quả **LightGBM giảm 46,94% MAE** (`4,151%` vs `7,823%`). |
| **06:30 – 08:00** | **Slide 6** | **TV2 — ML & Opt** | Đi qua **Sơ đồ 2** (nhấn mạnh cổng lỗi dữ liệu & cổng duyệt tay phim mới) và mô phỏng tuần `10–16/11/2025` tại `C01`: cắt `274 → 252` suất, đạt `5/5` SLA, tăng **`+40,48 triệu/tuần (+30,43%)`**. |
| **08:00 – 09:30** | **Slide 7** | **TV3 — BI & Chẩn đoán** | Trình bày 3 đòn bẩy Q4–Q6: phân tầng độ mạnh phim cho thấy MHL chỉ `4,06%` (phim yếu `1,09–1,20%`); khoảng trống F&B Online; và kết quả **DiD HC1 Thứ Ba 45k** (Parallel Trends `p=0,1422`, tổng DT/suất `p=0,5473` chưa tăng ròng → ghép Combo 49k). |
| **09:30 – 11:00** | **Slide 8** | **TV3 — BI & Chẩn đoán** | Bấm phóng to **Sơ đồ Swimlane 4**: tường thuật kịch bản thực tế tại **Galaxy Đà Nẵng (`C07`)** tháng `03–05/2025` (review *Âm thanh/Hình ảnh* tăng `12,5×`, trích dẫn `RV018707`, `RV018716`, phục hồi tháng 06 giảm `-11,76 đpt`) và lưu ý giới hạn tương quan `r = -0,029`. |
| **11:00 – 12:30** | **Slide 9** | **TV4 — AI Architect** | Bấm phóng to **Sơ đồ 3** giải thích kiến trúc 2 tầng chống bịa số (`30/30` câu Vòng 2, `5/5` chặn bẫy, `0` bịa số). **Chuyển nhanh tab mở Demo trực tiếp** `localhost:8501` (Dashboard 6/6 KPI `Δ=0`) & `localhost:8502` (gõ 1 câu tra cứu + 1 câu bẫy PII). |
| **12:30 – 13:30** | **Slide 10** | **TV4 — AI Architect** | Trình bày bảng lộ trình 5 đề xuất `P1–P5` gắn với **thiết kế Pilot / A/B Test 3–4 tuần** có nhóm đối chứng để giảm rủi ro trước khi nhân rộng. |
| **13:30 – 14:20** | **Slide 11** | **TV1 — Lead DA** | Trình bày dự toán **OpEx `13,1 triệu/tháng`** (nhấn mạnh API AI chỉ `500k/tháng` nhờ Local Synthesizer + Caching) và 5 rủi ro trọng yếu (`RSK-01..05`). |
| **14:20 – 15:00** | **Slide 12** | **TV1 — Lead DA** | Chốt lại **03 Quyết định cần Ban Giám đốc phê duyệt ngay** (Pilot 4 tuần P1/P4, A/B Test App P3, ngân sách OpEx & bật SPC cho `C07`). Cảm ơn & mời Q&A. |

---

## PHẦN 2: NGÂN HÀNG 10 CÂU HỎI PHẢN BIỆN CHUYÊN SÂU & ĐÁP ÁN CHUẨN (10 PHÚT Q&A)

### Câu 1 (Hạng mục C — Làm sạch dữ liệu): *“Vì sao nhóm xử lý 1.401 dòng bắp nước > 1 triệu bằng cách chia 1.000 mà không xóa bỏ? Và 7.870 vé giá 0đ thì giữ lại hay loại đi?”*
- **Trả lời chuẩn:** Qua kiểm tra phân phối giá bắp nước thực tế, các giao dịch hợp lệ nằm trong khoảng `30.000 – 250.000 đ`, trong khi đúng `1.401` dòng nhảy vọt lên `45.000.000 – 200.000.000 đ` (đúng bội số `×1.000` của giá combo thật). Nếu xóa sẽ làm mất `1.401` giao dịch thật và sai lệch tỷ lệ mua kèm (Attach Rate); chia `1.000` khôi phục đúng doanh thu F&B từ `252,69 tỷ` về `82,37 tỷ VNĐ`. Với `7.870` vé `price_paid = 0`, có `3.127` vé gắn `member_id` (đổi điểm/vé mời hợp lệ) — khách vẫn ngồi ghế thật nên **giữ lại** khi tính tỷ lệ lấp đầy & `SPP`, đồng thời báo cáo tách bạch `ADR` khi so sánh với bảng giá niêm yết.

### Câu 2 (Hạng mục C — Suất `seats_available = 0` & Chồng giờ): *“472 suất có `seats_available = 0` và 26.172 cặp suất chồng giờ xử lý ra sao để không làm méo tỷ lệ lấp đầy?”*
- **Trả lời chuẩn:** Với `472` suất `seats_available = 0`, tuyệt đối không chia cho 0; chúng em tách cờ và loại khỏi mẫu số tỷ lệ lấp đầy (đồng thời đối chiếu với `screens.seats` để cảnh báo IT). Với `26.172` cặp suất chồng giờ (nguyên nhân do POS xếp lưới cố định `135 phút` ngắn hơn phim dài `140–155 phút`, `min_gap = -20` phút), đây là lỗi lịch vận hành thực tế đã xảy ra nên vẫn giữ nguyên doanh thu lịch sử, nhưng trong **Bộ tối ưu MILP (Hạng mục D)** chúng em mã hóa thành **ràng buộc cứng `thời lượng + 20 phút dọn phòng`**, triệt tiêu `100%` chồng giờ (`0` vi phạm, `min_gap = 25` phút).

### Câu 3 (Hạng mục D — Nhu cầu bị cắt / Right-Censoring): *“Tại sao không huấn luyện mô hình dự báo trực tiếp trên số vé bán ra mà phải ước lượng nhu cầu bị cắt?”*
- **Trả lời chuẩn:** Ở các suất bán hết vé (`so_ve_ban == suc_chua`), nhu cầu thật bị chặn trần bởi số ghế phòng nhỏ (right-censoring). Nếu huấn luyện trực tiếp trên số vé bị chặn, mô hình sẽ học sai rằng phim đó chỉ có sức hút bằng đúng sức chứa phòng nhỏ, dẫn tới **đánh giá thấp nhu cầu thật** khi Bộ tối ưu MILP cân nhắc chuyển phim sang phòng Màn hình lớn. Chúng em ước lượng nhu cầu không chặn **chỉ trên tập Train (`< Q4/2025`)** để tránh rò rỉ dữ liệu, phát hiện `47.459,6` vé mất đi trên `4.007` suất hết vé; sau khi dự báo xong mới chặn cận trên `min(pred, capacity)` để tính doanh thu khả thi của từng phòng.

### Câu 4 (Hạng mục D — Chống rò rỉ dữ liệu 7 ngày): *“Nhóm chứng minh thế nào rằng mô hình dự báo trước 7 ngày (`T−7`) không bị rò rỉ dữ liệu tương lai (data leakage)?”*
- **Trả lời chuẩn:** Chúng em áp dụng **3 lớp khóa cứng**: (1) Chia tập tuyệt đối theo mốc thời gian: `Train < 2025-10-01` (`191.522` suất), `Hold-out Test = Q4/2025` (`27.495` suất) chỉ chấm 1 lần duy nhất; (2) Dùng `5-Fold Rolling TimeSeriesSplit` trên Train để chọn siêu tham số; (3) Toàn bộ biến trễ đều khóa `lag ≥ 7 ngày`, biến `opening_weekend_tickets` chỉ mở khi `tuoi_phim ≥ 9 ngày` (nếu phim mới tuần đầu thì điền giá trị trung bình theo thể loại–xuất xứ tính trên tập Train), và `prebooked_tickets_t7` chỉ đếm vé có `booking_ts ≤ show_start - 7 ngày`.

### Câu 5 (Hạng mục E — Q4 Phòng lớn vs Phòng nhỏ): *“Liệu phòng Màn hình lớn lấp đầy thấp (4,06%) có phải do sức chứa quá lớn (260–300 ghế) chứ không phải do xếp sai phim không?”*
- **Trả lời chuẩn:** Mẫu số sức chứa lớn là một phần nguyên nhân, nhưng **không giải thích được việc xếp phim yếu vào phòng lớn**. Để kiểm soát biến nhiễu độ mạnh phim, ở Q4 chúng em phân tầng phim thành 3 nhóm (`Mạnh Top 33% / Trung bình / Yếu Bottom 33%`). Kết quả cho thấy vẫn có tới `11.565` suất **phim yếu** bị xếp vào Màn hình lớn với lấp đầy chỉ **1,09%**, trong khi **phim mạnh** ở phòng nhỏ lại bán hết vé tới **3,63%** số suất. Đó là bằng chứng trực tiếp cho thấy hoán đổi phòng theo độ mạnh phim tạo ra giá trị thật.

### Câu 6 (Hạng mục E — Q6 DiD Thứ Ba 45k): *“Tại sao không so sánh thẳng Thứ Ba trước và sau 04/06/2024 mà phải dùng Difference-in-Differences (DiD)?”*
- **Trả lời chuẩn:** Mốc `04/06/2024` trùng đúng đầu kỳ **nghỉ hè học sinh (01/06–15/08)**. Nếu chỉ so sánh trước–sau trên ngày Thứ Ba, hiệu ứng tăng khách do mùa hè sẽ bị gán nhầm cho chương trình vé 45k. Dùng **DiD** lấy các ngày thường khác (`T2, T4, T5`) làm nhóm đối chứng giúp triệt tiêu yếu tố mùa vụ chung. Kiểm định **Parallel Trends tiền can thiệp đạt `p = 0,1422`** (không có khác biệt xu hướng trước 04/06/2024) và sai số chuẩn vững **White HC1** xác nhận: Thứ Ba tăng mạnh lấp đầy (`+5,41 đpt`) và doanh thu vé (`+59,3k`), nhưng giảm F&B (`-38,8k`) nên tổng doanh thu/suất (`+20,5k, p = 0,5473`) chưa đủ bằng chứng tăng ròng.

### Câu 7 (Hạng mục E — Q7 Tương quan vs Nhân quả & F1 NLP): *“Đánh giá xấu ở Galaxy Đà Nẵng (C07) có phải là nguyên nhân làm giảm tỷ lệ lấp đầy toàn hệ thống không? Bộ phân loại NLP có đáng tin không?”*
- **Trả lời chuẩn:** Bộ phân loại `TF-IDF + LinearSVC` được kiểm định trên tập chuẩn **240 mẫu gán nhãn thủ công (Gold Standard)** và đạt **Macro / Weighted F1 = 0,9581** (vượt xa ngưỡng `0,80`), nên tỷ trọng chủ đề rất đáng tin cậy. Tuy nhiên, khi chạy hồi quy trễ Two-way Fixed Effects trên toàn bộ 9 rạp, tương quan giữa review xấu tháng $t$ và lấp đầy tháng $t+1$ chỉ là **`r = -0,029 (p = 0,677)`**. Do đó nhóm **không khẳng định quan hệ nhân quả toàn hệ thống**, mà định vị cảnh báo `SPC +2σ` là **tín hiệu bảo trì thiết bị cục bộ** cho quản lý rạp can thiệp sớm.

### Câu 8 (Hạng mục F — Cỡ mẫu nhỏ & Độ tin cậy Dashboard): *“Khi quản lý rạp lọc sâu theo 1 phòng × 1 thể loại × 1 tuần, số liệu trên Dashboard có bị nhiễu không?”*
- **Trả lời chuẩn:** Có nguy cơ biến động mạnh khi cỡ mẫu nhỏ. Vì vậy, cả trên Dashboard BI (`localhost:8501`) và AI Agent (`localhost:8502`), chúng em đều tích hợp **Khu vực Minh bạch Độ tin cậy**: luôn hiển thị cỡ mẫu thực tế `n`, tự động bật **cảnh báo vàng khi `n < 30` suất**, luôn dùng **tỷ lệ lấp đầy có trọng số sức chứa** ($\sum \text{vé} / \sum \text{ghế}$) thay vì trung bình cộng thô, và kiểm định tự động **6/6 KPI khớp 100% (`Δ = 0`)** với báo cáo Hạng mục E.

### Câu 9 (Hạng mục G — Chống bịa số liệu của AI Agent): *“Làm sao đảm bảo AI Agent không bao giờ bịa ra một con số nghe có vẻ hợp lý khi Ban Giám đốc hỏi đột xuất?”*
- **Trả lời chuẩn:** Chúng em dùng **Kiến trúc 2 tầng tách biệt Tính toán và Diễn giải**: LLM tuyệt đối không được cộng/trừ/tính trung bình hay ước lượng; mọi con số đều đi ra từ **4 hàm Python/Pandas xác định** ở Tầng 1 và bắt buộc kèm khối **[Bằng chứng dữ liệu]** (phạm vi ngày, số bản ghi quét, công thức/MAE và mã `show_id` / `review_id` gốc). Thực nghiệm kiểm thử **30 câu qua 2 vòng** chứng minh: ngay cả ở Vòng 1 khi bộ tách tham số mắc 7 lỗi lọc, số câu **bịa số liệu vẫn bằng `0/30`**, và Vòng 2 đạt **`30/30` (100%)** kèm **`5/5` từ chối câu bẫy** bảo mật.

### Câu 10 (Hạng mục H — Tính thực tế của ROI & Chi phí 13,1 triệu/tháng): *“Con số tăng doanh thu +12,85 đến +19,28 tỷ/năm có bị cộng trùng giữa MILP (P1) và Đổi phòng (P2) không? Chi phí API 500k/tháng có quá lạc quan không?”*
- **Trả lời chuẩn:** Rất xác đáng — đó chính là lý do chúng em **không lấy tổng cộng dồn thô `25,71 tỷ/năm`**, mà đã **chiết khấu trùng lặp `25%–50%`** giữa P1 (MILP) và P2 (Đổi phòng) xuống còn dải ròng bảo thủ `12,85 – 19,28 tỷ/năm`, đồng thời tính ROI theo biên lợi nhuận gộp `40%` chứ không tính trên doanh thu thuần, và đề xuất chạy **Pilot 3–4 tuần có nhóm đối chứng** để đo tác động thực trước khi nhân rộng. Về chi phí API `500.000 đ/tháng`: do hệ thống dùng **Local Deterministic Synthesizer + Caching** xử lý tại chỗ `~70%` câu tra cứu định kỳ và chạy **NLP `TF-IDF + LinearSVC` 100% cục bộ (`0 đ` token)**, mức `500k/tháng` đã bao gồm biên dự phòng `10 triệu tokens/tháng` (dư thừa gấp >10 lần nhu cầu `1.200` câu hỏi/tháng của 9 cụm rạp).
