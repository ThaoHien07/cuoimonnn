"""
Galaxy Cinema Operations Analytics (GLX-OPS-DA-08)
Hạng mục D — Pipeline Hợp nhất End-to-End (`hang_muc_d_pipeline.py`)

Thực thi trọn gói 3 bước tái lập 100% (Python Deterministic Sandbox, 0 rò rỉ dữ liệu):
  Bước 1: Tạo `data_clean/showtime_analytics_mart.csv`, phân tách Train (< 2025-10-01)
          vs Hold-out Test Q4/2025, ước lượng Right-Censored Demand (Truncated Normal / IMR)
          và sinh 44 đặc trưng an toàn trước 7 ngày (`features_showtime_d.parquet`).
  Bước 2: Huấn luyện Naive Baseline, Ridge Regression & LightGBM (objective MAE)
          trên `unconstrained_demand_train` với 5-Fold Rolling TimeSeriesSplit CV,
          đánh giá một lần duy nhất trên Hold-out Q4/2025 (`best_occupancy_model.pkl`,
          `model_evaluation_q4_2025.xlsx`, `mae_comparison_q4.png`).
  Bước 3: Giải bài toán Tối ưu Lịch chiếu 1 tuần (10/11–16/11/2025) tại rạp trọng điểm
          C01 (Galaxy Trung Tâm) bằng MILP (`scipy.optimize.milp`) với ràng buộc +20 phút
          dọn phòng, Distributor SLA & chống tự ăn mòn (`lich_chieu_de_xuat_1_tuan.xlsx`).

Cách chạy:
  uv run --with duckdb --with pandas --with numpy --with scipy --with scikit-learn --with lightgbm --with matplotlib --with openpyxl python hang_muc_d_pipeline.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("Bước 1: Đặc trưng T-7 ngày & Ước lượng Nhu cầu bị cắt", ROOT / "src" / "step4_features_and_censored_d.py"),
    ("Bước 2: Huấn luyện Baseline/Ridge/LightGBM (5-Fold CV) & Đánh giá Q4/2025", ROOT / "src" / "step4_train_eval_q4_2025.py"),
    ("Bước 3: Tối ưu Lịch chiếu 1 Tuần bằng MILP (C01 — Q4/2025)", ROOT / "src" / "step4_schedule_optimizer_d.py"),
]


def run_all() -> None:
    t0 = time.time()
    print("=" * 78)
    print("GALAXY CINEMA OPS-DA (GLX-OPS-DA-08) — HẠNG MỤC D END-TO-END PIPELINE")
    print("=" * 78)
    for title, script_path in STEPS:
        print(f"\n>>> {title}")
        print(f"    Script: {script_path}")
        res = subprocess.run([sys.executable, str(script_path)], check=False)
        if res.returncode != 0:
            raise SystemExit(f"Pipeline stopped: {script_path.name} exited with code {res.returncode}")
    elapsed = round(time.time() - t0, 2)
    print("\n" + "=" * 78)
    print(f"HOÀN TẤT TOÀN BỘ PIPELINE HẠNG MỤC D TRONG {elapsed}s!")
    print("Các sản phẩm đầu ra:")
    for f in [
        "features_showtime_d.parquet",
        "best_occupancy_model.pkl",
        "model_evaluation_q4_2025.xlsx",
        "mae_comparison_q4.png",
        "lich_chieu_de_xuat_1_tuan.xlsx",
        "Bao_Cao_Du_Bao_Va_Xep_Lich_Hang_Muc_D.md",
    ]:
        p = ROOT / f
        status = f"{p.stat().st_size:,} bytes" if p.exists() else "CHƯA TẠO"
        print(f"  - {f:44s} : {status}")
    print("=" * 78)


if __name__ == "__main__":
    run_all()
