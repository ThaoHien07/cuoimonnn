# GALAXY CINEMA OPS-DA AGENT (Hồ sơ GLX-OPS-DA-08)

Nền tảng **Web Agent Phân tích Dữ liệu Vận hành Cụm rạp** phục vụ Ban Giám đốc Khối Vận hành Cụm rạp (9 cụm rạp Galaxy Cinema, giai đoạn 2024–2025, 8 tệp CSV ~4,97 triệu dòng).

> **Lưu ý bối cảnh học tập giả định:** Đây là hệ thống mô phỏng phục vụ dự án phân tích dữ liệu học tập (`GLX-OPS-DA-08`), không đại diện cho số liệu kinh doanh thực tế của Galaxy Cinema.

---

## Nguyên tắc Kiến trúc Cốt lõi

1. **Bảo mật 100% Client-Side:** Toàn bộ quá trình đọc và làm sạch 8 tệp CSV (`cinemas`, `screens`, `movies`, `showtimes`, `tickets`, `concessions`, `members`, `online_reviews`) chạy trực tiếp trên trình duyệt bằng `Papa.parse` (`worker: true`, `chunkSize: 2MB`) để không tràn RAM khi nạp `tickets.csv` (~3,88 triệu dòng) và **không gửi dữ liệu thô ra máy chủ bên ngoài**.
2. **Zero-Hallucination & Guardrails:** Mọi con số trên Dashboard và câu trả lời của AI Agent đều được tính trực tiếp từ bộ dữ liệu sạch trong bộ nhớ trình duyệt, kèm phạm vi dữ liệu và công thức. Hệ thống tự động từ chối nghiêm ngặt các câu hỏi bẫy về PII (`member_id`, SĐT, email), hợp đồng nội bộ hoặc phim chưa công bố.

---

## 6 Phân hệ Chức năng (Tương ứng Hạng mục A–H)

1. **Phân hệ 1 (`BG1` — Mục A):** Từ điển 7 KPI chuẩn, Ma trận kế hoạch Q1–Q8, Kiểm chứng tự động 7 phát biểu của Trưởng bộ phận, Đối sánh CGV & Beta Cinemas, và 3 Case Study AI/Data ngành rạp.
2. **Phân hệ 2 (`BG2`, `BG3` — Mục B, C):** Nạp trực tiếp 8 tệp CSV hoặc chạy chế độ **Dữ liệu Mẫu Kiểm Thử**; Hồ sơ hóa tự động; Engine làm sạch 8 quy tắc (khử 5.000 trùng `ticket_id`, chuẩn hóa 466.064 định dạng ngày, 11.758 kênh viết thường, 472 suất `seats_available = 0`, 1.401 lỗi đơn vị `concessions.amount`, phân bổ 27,01% F&B vãng lai) và tải `BG3_Cleaning_Rulebook.xlsx`.
3. **Phân hệ 3 (`BG4` — Mục D):** Đánh giá mô hình dự báo lấp đầy trên tập kiểm tra cố định **Q4/2025** (so sánh Baseline vs Mô hình 7 ngày theo toàn tập, phim mới tuần đầu, suất bán hết vé), ước lượng **Censored Demand**, và **Bộ Tối ưu Lịch chiếu Tuần (Schedule Optimizer)**.
4. **Phân hệ 4 (`BG5`, `BG6` — Mục E, F):** Dashboard 3 trang có bộ lọc (Cụm rạp, Loại phòng, Thể loại): Heatmap Thứ × Khung giờ, Đường cong tuổi phim, Phân tầng phim đối tác tại Màn hình lớn, Difference-in-Differences (DiD) vé 45k Thứ Ba (mốc 04/06/2024), và Cảnh báo bất thường đánh giá tại **Galaxy Đà Nẵng (C07)**.
5. **Phân hệ 5 (`BG7` — Mục G):** Khung chat tiếng Việt tương tác Zero-Hallucination & Trình chạy tự động **30 Câu hỏi Kiểm thử** (15 số liệu, 6 so sánh, 4 diễn giải, 5 câu bẫy).
6. **Phân hệ 6 (`BG8`, `BG9`, `BG10` — Mục H):** 4 sơ đồ quy trình bằng **Mermaid.js**, mô phỏng 2 kịch bản vận hành, và nút xuất trọn gói `GLX_OPS_DA08_Report.xlsx` + `GLX_OPS_DA08_Executive_Deck.pptx`.

---

## Cấu trúc Thư mục (Flat Root — Sẵn sàng Deploy Vercel)

```text
.
├── index.html               # Giao diện chính 6 phân hệ
├── style.css                # Giao diện Dark Cinematic chuẩn Galaxy Cinema
├── data.js                  # Gói dữ liệu mẫu tổng hợp chuẩn xác từ 8 tệp CSV thật
├── app.js                   # Streaming CSV Engine, Optimizer, Dashboard, AI Agent, Export
├── papaparse.min.js         # Thư viện đọc CSV Streaming (Client-side)
├── xlsx-style.bundle.js     # Thư viện xuất Excel (.xlsx)
├── pptxgen.bundle.js        # Thư viện xuất PowerPoint (.pptx)
├── vercel.json              # Cấu hình Vercel Static Hosting
├── datasets/                # 8 tệp CSV dữ liệu gốc (không bị chỉnh sửa)
├── docs/                    # BG1_analysis_plan.md, draft_BG2_profile.md, sample_100_reviews.csv
└── src/                     # Script Python profiling & xuất data.js
```

---

## Hướng dẫn Chạy Local (Windows / macOS / Linux)

> **Khuyến nghị:** Chạy qua local HTTP server (không mở trực tiếp bằng `file://`) để `Papa.parse` Web Worker hoạt động mượt mà với tệp lớn.

### Cách 1: Dùng Python (khuyến nghị)
```bash
python -m http.server 8088
```
hoặc nếu dùng `uv`:
```bash
uv run python -m http.server 8088
```
Mở trình duyệt tại: `http://localhost:8088/`

### Cách 2: Dùng Node.js (`npx serve`)
```bash
npx serve -l 8088 .
```

---

## Hướng dẫn Deploy lên Vercel (Không bị lỗi 404)

1. Đẩy các tệp ở thư mục gốc (`index.html`, `style.css`, `data.js`, `app.js`, `papaparse.min.js`, `xlsx-style.bundle.js`, `pptxgen.bundle.js`, `vercel.json`, `README.md`) lên GitHub Repository (không cần đẩy thư mục `datasets/` 343MB lên GitHub vì ứng dụng hỗ trợ nạp CSV trực tiếp từ máy người dùng và có sẵn `data.js` để chạy mẫu ngay lập tức).
2. Đăng nhập [Vercel](https://vercel.com/) → **Add New Project** → Import Repository.
3. Cấu hình dự án:
   - **Framework Preset:** `Other`
   - **Root Directory:** `./` (để mặc định)
   - **Build Command:** *(để trống)*
   - **Output Directory:** *(để trống)*
4. Bấm **Deploy** — Vercel sẽ tự động phục vụ `index.html` theo cấu hình `vercel.json`.
