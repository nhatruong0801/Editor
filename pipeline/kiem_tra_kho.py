#!/usr/bin/env python3
"""Kiểm tra toàn vẹn kho footage (fixity check) bằng checksum đã ghi lúc nhập thẻ.

Ổ cứng hỏng âm thầm (bit rot), file bị xóa nhầm, ổ mới sau khi chuyển kho thiếu file:
không ai biết cho đến lúc cần dùng. Script này đọc lại TỪNG file trong 01_Raw và so với
SHA-256 trong ingest-log.csv.

Dùng khi:
  - Định kỳ mỗi 6 tháng với mọi ổ lưu trữ (playbook/backup-3-2-1.md)
  - Sau khi chuyển kho sang phương tiện mới (Hiến pháp, Điều 1.4): chỉ xóa ổ cũ khi ổ mới báo 🟢
  - Trước khi xóa footage trên bất kỳ ổ nào

Ví dụ:
    python3 pipeline/kiem_tra_kho.py --du-an projects/2026-12_Gala-Cuoi-Nam --o /Volumes/LUU_TRU_2031
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path

from common import die, load_project, sha256_file


def expected_files(proj: Path) -> dict[str, tuple[str, int]]:
    """Đường dẫn tương đối trong 01_Raw → (sha256, dung lượng), lấy từ các dòng nhập thành công."""
    log = proj / "ingest-log.csv"
    if not log.exists():
        die(f"Không có {log}. Không có checksum gốc thì không kiểm chứng được kho.")
    out = {}
    with log.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["ket_qua"] not in ("OK", "DA_CO_SAN_OK") or not r["sha256"]:
                continue
            rel = f"D{r['ngay']}/CAM-{r['may']}/ROLL-{r['roll']}/{r['file_goc']}"
            out[rel] = (r["sha256"], int(r["dung_luong_byte"]))
    return out


def check(proj: Path, drive: Path) -> dict:
    name = load_project(proj)["ten"]
    raw = drive / name / "01_Raw"
    result = {"dung": [], "thieu": [], "sai": [], "la": []}
    expected = expected_files(proj)
    for rel, (sha, size) in sorted(expected.items()):
        f = raw / rel
        if not f.exists():
            result["thieu"].append(rel)
        elif f.stat().st_size != size or sha256_file(f) != sha:
            result["sai"].append(rel)
        else:
            result["dung"].append(rel)
    if raw.is_dir():
        for f in raw.rglob("*"):
            rel = f.relative_to(raw).as_posix()
            if f.is_file() and rel not in expected and not f.name.startswith("."):
                result["la"].append(rel)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    ap.add_argument("--o", required=True, nargs="+", help="Các ổ cần kiểm tra")
    a = ap.parse_args()
    proj = Path(a.du_an)
    bad_any = False
    report = proj / "kiem-tra-kho.csv"
    new = not report.exists()
    with report.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["thoi_gian", "o", "dung", "thieu", "sai", "la"])
        for d in map(Path, a.o):
            r = check(proj, d)
            bad = r["thieu"] or r["sai"]
            bad_any |= bool(bad)
            print(f"\n{'🔴' if bad else '🟢'} {d}: {len(r['dung'])} file đúng checksum"
                  f", {len(r['thieu'])} thiếu, {len(r['sai'])} SAI, {len(r['la'])} file lạ không có trong log")
            for k, label in (("thieu", "THIẾU"), ("sai", "SAI CHECKSUM"), ("la", "lạ")):
                for rel in r[k][:20]:
                    print(f"   {label}: {rel}")
            w.writerow([datetime.now().isoformat(timespec="seconds"), str(d),
                        len(r["dung"]), len(r["thieu"]), len(r["sai"]), len(r["la"])])
    if bad_any:
        die("KHO CÓ LỖI. Không xóa bất kỳ bản nào khác. Khôi phục file lỗi từ ổ còn đúng rồi kiểm tra lại.", 2)
    print("\n🟢 Kho nguyên vẹn.")


if __name__ == "__main__":
    main()
