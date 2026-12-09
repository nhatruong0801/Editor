#!/usr/bin/env python3
"""Báo cáo số liệu vận hành: không đo được thì không biết hệ thống đang tốt lên hay xấu đi.

Đọc ingest-log.csv và so-lieu-qc.csv của từng dự án trong projects/, tính:
  - Số sản phẩm, số phiên bản trung bình mỗi sản phẩm (càng gần 1 càng tốt)
  - Tỷ lệ đạt kiểm tra ngay lần đầu
  - Thời gian từ lúc nhập footage đến khi sản phẩm đầu tiên đạt kiểm tra
  - Lỗi kiểm tra hay gặp nhất (để sửa vào công thức hoặc checklist)

Ví dụ:
    python3 pipeline/so_lieu.py                 # mọi dự án
    python3 pipeline/so_lieu.py --du-an projects/2026-12_Phong-van-CEO
"""
from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from common import REPO


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def report(project: Path) -> dict | None:
    qc = read_csv(project / "so-lieu-qc.csv")
    ingest = read_csv(project / "ingest-log.csv")
    if not qc and not ingest:
        return None
    by_item = defaultdict(list)  # sản phẩm = tên file bỏ _vNN
    for r in qc:
        base = re.sub(r"_v\d+\.\w+$", "", r["file"])
        by_item[base].append(r)
    first_pass = sum(int(rows[0]["dat"]) for rows in by_item.values())
    versions = [len({r["file"] for r in rows}) for rows in by_item.values()]
    errors = Counter(e.strip() for r in qc for e in r["loi"].split(";") if e.strip())

    start = min((datetime.fromisoformat(r["thoi_gian"]) for r in ingest), default=None)
    passed = [datetime.fromisoformat(r["thoi_gian"]) for r in qc if r["dat"] == "1"]
    lead = (min(passed) - start).total_seconds() / 3600 if start and passed else None

    return {
        "du_an": project.name,
        "san_pham": len(by_item),
        "phien_ban_tb": sum(versions) / len(versions) if versions else 0,
        "dat_lan_dau": first_pass / len(by_item) if by_item else 0,
        "gio_den_ban_dat_dau": lead,
        "gb_footage": sum(int(r["dung_luong_byte"]) for r in ingest if r["ket_qua"] != "LOI_CHECKSUM")
                      / 1e9 / max(len({r["dich"].split("/01_Raw")[0] for r in ingest}) or 1, 1),
        "loi_hay_gap": errors.most_common(3),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", nargs="*")
    a = ap.parse_args()
    projects = [Path(p) for p in a.du_an] if a.du_an else \
        sorted(p for p in (REPO / "projects").iterdir() if p.is_dir() and p.name != "_mau")

    rows = [r for p in projects if (r := report(p))]
    if not rows:
        print("Chưa có số liệu. Số liệu được ghi khi chạy ingest.py và qc.py --du-an.")
        return
    print(f"{'Dự án':<32}{'SP':>4}{'PB/SP':>7}{'Đạt lần 1':>11}{'Giờ→đạt':>9}{'GB':>8}")
    for r in rows:
        lead = f"{r['gio_den_ban_dat_dau']:.1f}" if r["gio_den_ban_dat_dau"] is not None else "—"
        print(f"{r['du_an'][:31]:<32}{r['san_pham']:>4}{r['phien_ban_tb']:>7.1f}"
              f"{r['dat_lan_dau']:>10.0%}{lead:>9}{r['gb_footage']:>8.1f}")
        if r["loi_hay_gap"]:
            print(f"{'':<4}Lỗi hay gặp: " + ", ".join(f"{e} ({n})" for e, n in r["loi_hay_gap"]))
    print("\nPB/SP: số phiên bản trên mỗi sản phẩm · Giờ→đạt: từ lúc nhập footage đến bản đầu tiên đạt kiểm tra")
    print("Ghi kết luận vào playbook/nhat-ky-cai-tien.md (xem playbook/do-luong.md).")


if __name__ == "__main__":
    main()
