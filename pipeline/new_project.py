#!/usr/bin/env python3
"""Tạo dự án mới theo khung chuẩn.

Ví dụ:
    python3 pipeline/new_project.py --ten "Gala-Cuoi-Nam" --ngach event
    python3 pipeline/new_project.py --ten "Gala-Cuoi-Nam" --ngach event --media /Volumes/MASTER_1
"""
from __future__ import annotations

import argparse
import shutil
from datetime import date
from pathlib import Path

from common import MEDIA_DIRS, RECIPES, REPO, die, load_recipe, slugify


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ten", required=True, help="Tên dự án (có dấu cũng được, sẽ tự bỏ dấu)")
    ap.add_argument("--ngach", required=True, help="Tên công thức trong recipes/, ví dụ: event, vo-thuat")
    ap.add_argument("--thang", default=date.today().strftime("%Y-%m"), help="YYYY-MM, mặc định là tháng này")
    ap.add_argument("--media", nargs="*", default=[],
                    help="Các ổ/thư mục gốc để tạo sẵn cấu trúc media (Master 1, Master 2, Drive đã mount...)")
    ap.add_argument("--thu-muc", default=str(REPO / "projects"), help="Nơi tạo hồ sơ dự án (mặc định projects/)")
    args = ap.parse_args()

    recipe = load_recipe(args.ngach)  # báo lỗi ngay nếu sai tên ngách
    name = f"{args.thang}_{slugify(args.ten)}"
    proj = Path(args.thu_muc) / name
    if proj.exists():
        die(f"Dự án đã tồn tại: {proj}")

    shutil.copytree(REPO / "projects" / "_mau", proj)
    (proj / "du-an.yaml").write_text(
        f'# Cấu hình dự án (máy đọc)\n'
        f'ten: "{name}"\n'
        f'ngach: {args.ngach}\n'
        f'ngay_tao: "{date.today().isoformat()}"\n',
        encoding="utf-8",
    )
    shutil.copy2(RECIPES / f"{args.ngach}.yaml", proj / "cong-thuc.yaml")  # bản sao công thức tại thời điểm tạo
    brief = proj / "brief.md"
    brief.write_text(
        brief.read_text(encoding="utf-8")
        .replace("{{TEN_DU_AN}}", name)
        .replace("{{NGACH}}", args.ngach)
        .replace("{{MUC_DICH_NGACH}}", str(recipe.get("muc_dich", ""))),
        encoding="utf-8",
    )
    print(f"✅ Đã tạo dự án: {proj}  (ngách: {args.ngach})")

    for root in args.media:
        base = Path(root) / name
        for d in MEDIA_DIRS:
            (base / d).mkdir(parents=True, exist_ok=True)
        print(f"✅ Đã tạo cấu trúc media: {base}")

    if not args.media:
        print("ℹ️  Chưa tạo thư mục media. Cấu trúc chuẩn trên ổ/Drive:")
        print(f"   {name}/  " + "  ".join(MEDIA_DIRS))


if __name__ == "__main__":
    main()
