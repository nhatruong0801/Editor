#!/usr/bin/env python3
"""Nhập dữ liệu từ thẻ nhớ hoặc thư mục footage có sẵn: copy có checksum vào nhiều ổ, đổi tên chuẩn, ghi log.

Quy tắc (Hiến pháp, Điều 1): chỉ khi script báo "AN TOÀN ĐỂ FORMAT THẺ" mới được trả thẻ.

Ví dụ:
    python3 pipeline/ingest.py --nguon /Volumes/CARD_A --ngay 2 --may A \\
        --dich /Volumes/MASTER_1 /Volumes/MASTER_2 \\
        --du-an projects/2026-12_Gala-Cuoi-Nam
"""
from __future__ import annotations

import argparse
import csv
import getpass
import shutil
from datetime import datetime
from pathlib import Path

from common import die, load_project, media_files, sha256_file, slugify

LOG_FIELDS = ["thoi_gian", "nguoi_nhap", "the_nho", "ngay", "may", "file_goc",
              "file_moi", "dung_luong_byte", "sha256", "dich", "ket_qua"]


def new_name(src: Path, day: int, cam: str) -> str:
    prefix = f"D{day}_CAM-{cam}_"
    clean = slugify(src.stem) + src.suffix  # bỏ dấu, bỏ khoảng trắng (playbook/dat-ten.md)
    return clean if clean.startswith(prefix) else prefix + clean


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nguon", required=True, help="Thư mục thẻ nhớ")
    ap.add_argument("--ngay", required=True, type=int, help="Ngày thứ mấy của dự án (1, 2, ...)")
    ap.add_argument("--may", required=True, help="Tên máy: A, B, DRONE, AUDIO...")
    ap.add_argument("--dich", required=True, nargs="+", help="Các ổ đích (ít nhất 2 theo quy tắc 3-2-1)")
    ap.add_argument("--du-an", required=True, help="Thư mục dự án trong repo, ví dụ projects/2026-12_Ten")
    args = ap.parse_args()

    src_root = Path(args.nguon)
    proj = Path(args.du_an)
    cfg = load_project(proj)
    name = cfg["ten"]
    cam = args.may.upper()

    if not src_root.is_dir():
        die(f"Không thấy thẻ nhớ: {src_root}")
    if len(args.dich) < 2:
        print("⚠️  Chỉ có 1 ổ đích. Hiến pháp yêu cầu ít nhất 2 bản trước khi format thẻ.")

    files = media_files(src_root)
    if not files:
        die(f"Không tìm thấy file media trong {src_root}")

    log_path = proj / "ingest-log.csv"
    new_log = not log_path.exists() or log_path.stat().st_size == 0
    user = getpass.getuser()
    ok_all = True
    total = 0

    with log_path.open("a", newline="", encoding="utf-8") as fh:
        log = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        if new_log:
            log.writeheader()

        for i, src in enumerate(files, 1):
            src_hash = sha256_file(src)
            size = src.stat().st_size
            total += size
            target_name = new_name(src, args.ngay, cam)
            print(f"[{i}/{len(files)}] {src.name} → {target_name}")

            for dest_root in args.dich:
                dest_dir = Path(dest_root) / name / "01_Raw" / f"D{args.ngay}" / f"CAM-{cam}"
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = dest_dir / target_name

                if dest.exists() and sha256_file(dest) == src_hash:
                    result = "DA_CO_SAN_OK"
                else:
                    if dest.exists():
                        dest = dest.with_name(f"{dest.stem}_dup{datetime.now():%H%M%S}{dest.suffix}")
                    shutil.copy2(src, dest)
                    result = "OK" if sha256_file(dest) == src_hash else "LOI_CHECKSUM"

                if result == "LOI_CHECKSUM":
                    ok_all = False
                    print(f"   ❌ {dest_root}: checksum SAI")
                else:
                    print(f"   ✅ {dest_root}: {result}")

                log.writerow({
                    "thoi_gian": datetime.now().isoformat(timespec="seconds"),
                    "nguoi_nhap": user, "the_nho": str(src_root), "ngay": args.ngay, "may": cam,
                    "file_goc": str(src.relative_to(src_root)), "file_moi": target_name,
                    "dung_luong_byte": size, "sha256": src_hash, "dich": str(dest), "ket_qua": result,
                })

    gb = total / 1e9
    print(f"\nTổng: {len(files)} file, {gb:.2f} GB, {len(args.dich)} ổ đích. Log: {log_path}")
    if ok_all and len(args.dich) >= 2:
        print("🟢 AN TOÀN ĐỂ FORMAT THẺ / XÓA NGUỒN (đã đủ 2 bản, checksum khớp).")
    elif ok_all:
        print("🟡 Checksum khớp nhưng mới có 1 bản. CHƯA được format thẻ.")
    else:
        die("🔴 CÓ LỖI CHECKSUM. KHÔNG FORMAT THẺ. Copy lại file lỗi và báo Lead.", 2)


if __name__ == "__main__":
    main()
