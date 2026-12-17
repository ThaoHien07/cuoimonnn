"""
Galaxy Cinema Operations Analytics (GLX-OPS-DA-08)
Hạng mục E — Pipeline Phân tích Chẩn đoán Hợp nhất (`hang_muc_e_pipeline.py`)

Thực thi tuần tự toàn bộ 3 bước Lệnh E1–E3 (100% Python Deterministic Sandbox):
  - Bước E1 (`src/step5_hang_muc_e_q1_q3.py`): Thống kê mô tả, Q1 (95% CI, EB, 2 biểu đồ),
    Q2 (tổng hợp BG4), Q3 (4 cặp kiểm định giả thuyết H0/H1).
  - Bước E2 (`src/step5_hang_muc_e_q4_q6.py`): Q4 (Phòng lớn vs Nhỏ × Độ mạnh phim & mô phỏng
    đổi phòng), Q5 (Bắp nước theo Kênh/Thứ/Khung giờ/Thể loại), Q6 (DiD Thứ Ba 45k + Parallel Trends).
  - Bước E3 (`src/step5_hang_muc_e_q7_q8.py`): Q7 (NLP Gold Standard 240 mẫu, F1 >= 0.80,
    SPC bất thường & đối chiếu lấp đầy) và Q8 (Ma trận 5 hành động chiến lược).

Cách chạy:
  uv run --with duckdb --with pandas --with numpy --with scipy --with scikit-learn --with matplotlib --with openpyxl python hang_muc_e_pipeline.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Bước E1: Thống kê Mô tả, Q1, Q2 & Q3", ROOT / "src" / "step5_hang_muc_e_q1_q3.py"),
    ("Bước E2: Phân tích Chuyên sâu Q4, Q5 & Q6 (DiD)", ROOT / "src" / "step5_hang_muc_e_q4_q6.py"),
    ("Bước E3: NLP Phân loại Đánh giá Q7 & Ma trận Q8", ROOT / "src" / "step5_hang_muc_e_q7_q8.py"),
]


def run_all() -> None:
    t0 = time.time()
    print("=" * 78)
    print("GALAXY CINEMA OPS-DA (GLX-OPS-DA-08) — HẠNG MỤC E DIAGNOSTIC PIPELINE")
    print("=" * 78)
    for title, script_path in STEPS:
        print(f"\n>>> {title}")
        res = subprocess.run([sys.executable, str(script_path)], check=False)
        if res.returncode != 0:
            raise SystemExit(f"Pipeline stopped: {script_path.name} exited with code {res.returncode}")
    print(f"\nHOÀN TẤT TOÀN BỘ HẠNG MỤC E TRONG {time.time() - t0:.2f}s!")


if __name__ == "__main__":
    run_all()
