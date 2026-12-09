#!/usr/bin/env python3
"""Nhập dữ liệu từ thẻ nhớ hoặc thư mục footage có sẵn theo chuẩn DIT.

- Copy NGUYÊN VẸN cả thẻ: mọi file (cả XML, LRF, thumbnail...), giữ nguyên tên và cấu trúc thư mục.
  Không bao giờ đổi tên file gốc: nhiều định dạng (R3D, BRAW, AVCHD, XAVC) hỏng hoặc mất metadata khi bị đổi tên.
- Mỗi thẻ là một ROLL:  01_Raw/D<ngày>/CAM-<máy>/ROLL-<nn>/<cấu trúc thẻ giữ nguyên>
- Đọc thẻ MỘT lần, ghi ra mọi ổ đích cùng lúc, rồi đọc lại từng ổ đích để so SHA-256.
- Kiểm tra dung lượng trống trước khi copy.
- Chạy lại an toàn: nhận ra thẻ đã nhập (cùng ngày, cùng máy) và chỉ copy phần còn thiếu.

Quy tắc (Hiến pháp, Điều 1): chỉ khi script báo 🟢 mới được format thẻ / xóa nguồn.

Ví dụ:
    python3 pipeline/ingest.py --nguon /Volumes/CARD_A --ngay 2 --may A \\
        --dich /Volumes/MASTER_1 /Volumes/MASTER_2 \\
        --du-an projects/2026-12_Gala-Cuoi-Nam
"""
from __future__ import annotations

import argparse
import csv
import getpass
import hashlib
import os
import shutil
from datetime import datetime
from pathlib import Path

from common import die, human_size, is_junk, load_project, sha256_file
from luu_ho_so import backup_all

LOG_FIELDS = ["thoi_gian", "nguoi_nhap", "the_nho", "the_id", "ngay", "may", "roll",
              "file_goc", "dung_luong_byte", "sha256", "dich", "ket_qua"]
CHUNK = 8 * 1024 * 1024


def card_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*") if p.is_file() and not is_junk(p))


def card_fingerprint(root: Path, files: list[Path]) -> str:
    """Nhận diện thẻ mà không cần đọc nội dung: đường dẫn + dung lượng + thời gian sửa của mọi file."""
    h = hashlib.sha256()
    for f in files:
        st = f.stat()
        h.update(f"{f.relative_to(root).as_posix()}|{st.st_size}|{int(st.st_mtime)}\n".encode())
    return h.hexdigest()[:16]


def read_log(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pick_roll(log: list[dict], fp: str, day: int, cam: str, dests: list[Path], name: str) -> tuple[str, bool]:
    """Trả về (roll, đã_từng_nhập). Thẻ đã nhập thì dùng lại roll cũ."""
    for r in log:
        if r.get("the_id") == fp and r.get("ngay") == str(day) and r.get("may") == cam:
            return r["roll"], True
    used = set()
    for d in dests:
        cam_dir = d / name / "01_Raw" / f"D{day}" / f"CAM-{cam}"
        if cam_dir.is_dir():
            used |= {p.name[5:] for p in cam_dir.iterdir() if p.is_dir() and p.name.startswith("ROLL-")}
    used |= {r["roll"] for r in log if r.get("ngay") == str(day) and r.get("may") == cam}
    n = 1
    while f"{n:02}" in used:
        n += 1
    return f"{n:02}", False


def copy_tee(src: Path, dests: list[Path]) -> str:
    """Đọc nguồn một lần, ghi ra mọi đích, trả về SHA-256 của nguồn."""
    h = hashlib.sha256()
    tmps = [d.with_name(d.name + ".dang-copy") for d in dests]
    for t in tmps:
        t.parent.mkdir(parents=True, exist_ok=True)
    outs = [t.open("wb") for t in tmps]
    try:
        with src.open("rb") as f:
            while block := f.read(CHUNK):
                h.update(block)
                for o in outs:
                    o.write(block)
        for o in outs:
            o.flush()
            os.fsync(o.fileno())
    finally:
        for o in outs:
            o.close()
    for t, d in zip(tmps, dests):
        shutil.copystat(src, t)
        t.replace(d)  # chỉ có tên thật khi đã ghi xong: không bao giờ để lại file dở dang mang tên thật
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nguon", required=True, help="Thẻ nhớ hoặc thư mục footage")
    ap.add_argument("--ngay", required=True, type=int, help="Ngày thứ mấy của dự án (1, 2, ...)")
    ap.add_argument("--may", required=True, help="Tên máy: A, B, DRONE, AUDIO...")
    ap.add_argument("--dich", required=True, nargs="+", help="Các ổ đích (ít nhất 2 theo quy tắc 3-2-1)")
    ap.add_argument("--du-an", required=True, help="Thư mục dự án, ví dụ projects/2026-12_Ten")
    args = ap.parse_args()

    src_root, proj = Path(args.nguon), Path(args.du_an)
    name = load_project(proj)["ten"]
    cam = args.may.upper()
    dest_roots = [Path(d) for d in args.dich]

    if not src_root.is_dir():
        die(f"Không thấy nguồn: {src_root}")
    for d in dest_roots:
        if not d.is_dir():
            die(f"Không thấy ổ đích: {d} (ổ đã cắm chưa?)")
    if len(dest_roots) < 2:
        print("⚠️  Chỉ có 1 ổ đích. Hiến pháp yêu cầu ít nhất 2 bản trước khi format thẻ.")

    files = card_files(src_root)
    if not files:
        die(f"Nguồn trống: {src_root}")

    log_path = proj / "ingest-log.csv"
    log = read_log(log_path)
    fp = card_fingerprint(src_root, files)
    roll, seen = pick_roll(log, fp, args.ngay, cam, dest_roots, name)
    last = {r["dich"]: r for r in log}  # kết quả gần nhất của từng file đích
    roll_dirs = [d / name / "01_Raw" / f"D{args.ngay}" / f"CAM-{cam}" / f"ROLL-{roll}" for d in dest_roots]

    # Việc cần làm: file nào chưa có (hoặc khác dung lượng) ở ổ nào
    plan = []
    for f in files:
        rel = f.relative_to(src_root)
        targets = [rd / rel for rd in roll_dirs]
        missing = [t for t in targets
                   if not (t.exists() and t.stat().st_size == f.stat().st_size)
                   or last.get(str(t), {}).get("ket_qua") == "LOI_CHECKSUM"]  # lần trước hỏng: copy lại
        plan.append((f, rel, targets, missing))

    need_bytes = {d: 0 for d in dest_roots}
    for f, _, _, missing in plan:
        for t in missing:
            for d in dest_roots:
                if d in t.parents:
                    need_bytes[d] += f.stat().st_size
    for d, b in need_bytes.items():
        free = shutil.disk_usage(d).free
        if b > free * 0.98:
            die(f"Ổ {d} không đủ chỗ: cần {human_size(b)}, còn {human_size(free)}. Chưa copy gì cả.")

    total = sum(f.stat().st_size for f in files)
    print(f"📥 Thẻ {src_root.name} → D{args.ngay} / CAM-{cam} / ROLL-{roll}"
          f"{' (đã nhập trước đó, chỉ bổ sung phần thiếu)' if seen else ''}")
    print(f"   {len(files)} file, {human_size(total)}, {len(dest_roots)} ổ đích")

    ok_all = True
    user = getpass.getuser()
    new_log = not log_path.exists() or log_path.stat().st_size == 0
    with log_path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        if new_log:
            w.writeheader()
        for i, (f, rel, targets, missing) in enumerate(plan, 1):
            size = f.stat().st_size
            src_hash = copy_tee(f, missing) if missing else None
            results = []
            for t in targets:
                prev = last.get(str(t))
                if t not in missing and prev and prev["ket_qua"] in ("OK", "DA_CO_SAN_OK"):
                    src_hash = src_hash or prev["sha256"]  # log đã xác nhận file này: không đọc lại
                    results.append((t, "DA_CO_SAN_OK"))
                    continue
                src_hash = src_hash or sha256_file(f)
                ok = sha256_file(t) == src_hash
                results.append((t, ("OK" if t in missing else "DA_CO_SAN_OK") if ok else "LOI_CHECKSUM"))
            bad = [t for t, s in results if s == "LOI_CHECKSUM"]
            ok_all &= not bad
            mark = "❌" if bad else ("✅" if missing else "✔️ ")
            print(f"[{i}/{len(plan)}] {mark} {rel.as_posix()}" + (f"  — checksum SAI ở {len(bad)} ổ" if bad else ""))
            for t, status in results:
                w.writerow({
                    "thoi_gian": datetime.now().isoformat(timespec="seconds"), "nguoi_nhap": user,
                    "the_nho": str(src_root), "the_id": fp, "ngay": args.ngay, "may": cam, "roll": roll,
                    "file_goc": rel.as_posix(), "dung_luong_byte": size, "sha256": src_hash,
                    "dich": str(t), "ket_qua": status,
                })

    print(f"\nLog: {log_path}")
    # Log checksum là bằng chứng duy nhất của footage: không để nó chỉ nằm trên laptop
    log_safe = backup_all(proj, dest_roots, quiet=True)
    if not log_safe:
        print("⚠️  Chưa sao lưu được hồ sơ dự án ra ổ đích. Chạy pipeline/luu_ho_so.py.")
    if ok_all and len(dest_roots) >= 2:
        print("🟢 AN TOÀN ĐỂ FORMAT THẺ / XÓA NGUỒN (đủ 2 bản, checksum khớp toàn bộ thẻ).")
    elif ok_all:
        print("🟡 Checksum khớp nhưng mới có 1 bản. CHƯA được format thẻ.")
    else:
        die("🔴 CÓ LỖI CHECKSUM. KHÔNG FORMAT THẺ. Chạy lại lệnh này để copy lại file lỗi, rồi báo Lead.", 2)


if __name__ == "__main__":
    main()
