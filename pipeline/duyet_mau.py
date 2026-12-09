#!/usr/bin/env python3
"""Duyệt mẫu một lô clip, rồi quyết định có được giao cả lô hay không (Hiến pháp, Điều 4.3).

Làm 100 clip thì không ai xem kỹ được cả 100. Luật: người duyệt xem một MẪU ngẫu nhiên.
Tỷ lệ lỗi trong mẫu thấp hơn ngưỡng của công thức thì lô được giao; cao hơn thì sửa công thức và dựng lại.

Bước 1 — Rút mẫu (ngẫu nhiên, ghi lại được, không ai tự chọn clip đẹp để duyệt):
    python3 pipeline/duyet_mau.py rut --du-an projects/X --lo /Volumes/M1/X/03_Review/*.mp4
    → tạo projects/X/duyet-mau/<lo>.csv. Người duyệt xem từng file trong mẫu, điền cột ket_qua: dat / loi,
      và cột ghi_chu (lỗi gì).

Bước 2 — Kết luận:
    python3 pipeline/duyet_mau.py ket-luan --du-an projects/X --lo <lo>
    → 🟢 ĐƯỢC GIAO khi: mọi file của lô đã ĐẠT kiểm tra kỹ thuật (qc.py), mọi file trong mẫu đã được duyệt,
      và tỷ lệ lỗi ≤ nguong_loi_toi_da của công thức. Ngược lại 🔴.

Ngưỡng đọc từ công thức của dự án: ty_le_duyet_mau (mặc định 0.1), nguong_loi_toi_da (mặc định 0.1).
Lô nhỏ (≤ 10 clip) luôn duyệt hết.
"""
from __future__ import annotations

import argparse
import csv
import getpass
import math
import random
from datetime import datetime
from pathlib import Path

from common import die, project_recipe

FIELDS = ["file", "trong_mau", "ket_qua", "ghi_chu", "nguoi_duyet"]


def sample_size(n: int, rate: float) -> int:
    if n <= 10:
        return n
    return min(n, max(10, math.ceil(n * rate)))


def qc_status(proj: Path) -> dict[str, bool]:
    """Kết quả kiểm tra kỹ thuật GẦN NHẤT của từng file."""
    log = proj / "so-lieu-qc.csv"
    status = {}
    if log.exists():
        with log.open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                status[r["file"]] = r["dat"] == "1"
    return status


def cmd_rut(proj: Path, files: list[str], lo: str | None, seed: int | None) -> Path:
    recipe = project_recipe(proj)
    names = sorted({Path(f).name for f in files})
    if not names:
        die("Lô trống.")
    lo = lo or datetime.now().strftime("lo-%Y%m%d-%H%M%S")
    out = proj / "duyet-mau" / f"{lo}.csv"
    if out.exists():
        die(f"Lô {lo} đã rút mẫu rồi ({out}). Không rút lại để chọn mẫu khác.")
    seed = seed if seed is not None else random.SystemRandom().randrange(10**9)
    k = sample_size(len(names), float(recipe.get("ty_le_duyet_mau", 0.1)))
    picked = set(random.Random(seed).sample(names, k))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as fh:
        fh.write(f"# lo={lo} seed={seed} rut_luc={datetime.now().isoformat(timespec='seconds')} "
                 f"nguoi_rut={getpass.getuser()} tong={len(names)} mau={k}\n")
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for n in names:
            w.writerow({"file": n, "trong_mau": int(n in picked), "ket_qua": "", "ghi_chu": "", "nguoi_duyet": ""})
    print(f"🎲 Lô {lo}: {len(names)} clip, rút {k} clip để duyệt (seed {seed}).")
    for n in sorted(picked):
        print(f"   → {n}")
    print(f"\nĐiền cột ket_qua (dat / loi) cho các dòng trong_mau = 1 tại: {out}")
    return out


def read_batch(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig") as fh:
        lines = [ln for ln in fh if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def cmd_ket_luan(proj: Path, lo: str) -> bool:
    recipe = project_recipe(proj)
    limit = float(recipe.get("nguong_loi_toi_da", 0.1))
    path = proj / "duyet-mau" / f"{lo}.csv"
    if not path.exists():
        die(f"Không thấy {path}. Chạy bước 'rut' trước.")
    rows = read_batch(path)
    qc = qc_status(proj)
    reasons = []

    not_qc = [r["file"] for r in rows if not qc.get(r["file"], False)]
    if not_qc:
        reasons.append(f"{len(not_qc)} file chưa ĐẠT kiểm tra kỹ thuật (qc.py): {', '.join(not_qc[:5])}")

    sample = [r for r in rows if r["trong_mau"] == "1"]
    pending = [r["file"] for r in sample if r["ket_qua"].strip().lower() not in ("dat", "loi")]
    if pending:
        reasons.append(f"{len(pending)} file trong mẫu chưa được duyệt: {', '.join(pending[:5])}")
    errors = [r for r in sample if r["ket_qua"].strip().lower() == "loi"]
    rate = len(errors) / len(sample) if sample else 1.0
    if not pending and rate > limit:
        reasons.append(f"tỷ lệ lỗi mẫu {rate:.0%} vượt ngưỡng {limit:.0%}")

    print(f"Lô {lo}: {len(rows)} clip, mẫu {len(sample)}, lỗi {len(errors)} ({rate:.0%}), ngưỡng {limit:.0%}")
    for r in errors:
        print(f"   ❌ {r['file']}: {r['ghi_chu']}")
    ok = not reasons
    with (proj / "duyet-mau" / "ket-luan.csv").open("a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerow([datetime.now().isoformat(timespec="seconds"), lo, len(rows), len(sample),
                                 len(errors), "DUOC_GIAO" if ok else "KHONG", "; ".join(reasons)])
    if ok:
        print("🟢 ĐƯỢC GIAO CẢ LÔ.")
    else:
        print("🔴 CHƯA ĐƯỢC GIAO:")
        for x in reasons:
            print(f"   - {x}")
        if errors:
            print("   Lỗi trong mẫu là lỗi của công thức hoặc dữ liệu: sửa vào recipes/ hoặc danh sách dựng,"
                  " dựng lại CẢ LÔ, rồi rút mẫu mới (Hiến pháp, Điều 5.2).")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="lenh", required=True)
    r = sub.add_parser("rut", help="Rút mẫu ngẫu nhiên từ một lô")
    r.add_argument("--du-an", required=True)
    r.add_argument("--lo", help="Tên lô (mặc định theo thời gian)")
    r.add_argument("--seed", type=int, help="Chỉ dùng cho test")
    r.add_argument("files", nargs="+")
    k = sub.add_parser("ket-luan", help="Kết luận lô được giao hay không")
    k.add_argument("--du-an", required=True)
    k.add_argument("--lo", required=True)
    a = ap.parse_args()
    proj = Path(a.du_an)
    if a.lenh == "rut":
        cmd_rut(proj, a.files, a.lo, a.seed)
    elif not cmd_ket_luan(proj, a.lo):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
