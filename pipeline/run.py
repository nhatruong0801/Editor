#!/usr/bin/env python3
"""Chạy dây chuyền cho một dự án: Proxy → Phân tích (theo công thức ngách) → Gợi ý cảnh.

Chạy lại bao nhiêu lần cũng được: việc đã xong sẽ được bỏ qua.
Có thể đặt lịch chạy định kỳ (cron, Task Scheduler) để máy tự xử lý footage mới.

Ví dụ:
    python3 pipeline/run.py --du-an projects/2026-12_Gala --media /Volumes/MASTER_1/2026-12_Gala
"""
from __future__ import annotations

import argparse
from pathlib import Path

from analyze import analyze_all
from common import load_project
from proxy import build_all


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True, help="Thư mục dự án trong repo")
    ap.add_argument("--media", required=True, help="Thư mục media của dự án (chứa 01_Raw)")
    ap.add_argument("--bo-proxy", action="store_true", help="Bỏ qua bước tạo proxy")
    a = ap.parse_args()

    project, media = Path(a.du_an), Path(a.media)
    cfg = load_project(project)
    print(f"▶ Dự án {cfg['ten']} · ngách {cfg['ngach']}")

    if not a.bo_proxy:
        print("\n[1/2] Proxy")
        build_all(media)
    print("\n[2/2] Phân tích + gợi ý cảnh")
    analyze_all(project, media)

    print("\n✅ Xong. Bước tiếp theo của người: mở goi-y-canh.csv, chọn cảnh, dựng theo công thức ngách.")


if __name__ == "__main__":
    main()
