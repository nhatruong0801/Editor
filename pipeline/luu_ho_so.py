#!/usr/bin/env python3
"""Sao lưu hồ sơ dự án sang ổ Master (và thư mục Drive đã đồng bộ về máy).

Hồ sơ dự án (brief, ingest-log có checksum, lời thoại, danh sách dựng, số liệu, báo cáo kiểm tra)
KHÔNG lên GitHub (Hiến pháp, Điều 8.3). Nếu chỉ nằm trên laptop thì laptop hỏng là mất:
mất cả bằng chứng checksum của footage. Script này chép hồ sơ vào <ổ>/<du-an>/Ho-So/ trên mọi ổ đích.

- Chỉ chép file mới hoặc đã đổi, kiểm tra SHA-256 sau khi chép.
- Không bao giờ xóa gì ở đích: bản cũ của file đã đổi được giữ trong Ho-So/_ban-cu/<thời gian>/.
- Chạy cuối mỗi ngày làm việc (playbook/backup-3-2-1.md). ingest.py cũng tự gọi sau mỗi lần nhập thẻ.

Ví dụ:
    python3 pipeline/luu_ho_so.py --du-an projects/2026-12_Gala-Cuoi-Nam \\
        --dich /Volumes/MASTER_1 /Volumes/MASTER_2 "~/Google Drive/My Drive/Editor - He thong hau ky/Du-An"
"""
from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path

from common import die, is_junk, load_project, sha256_file

SKIP_DIRS = {"__pycache__"}


def project_files(proj: Path) -> list[Path]:
    return sorted(p for p in proj.rglob("*")
                  if p.is_file() and not is_junk(p) and not SKIP_DIRS & set(p.relative_to(proj).parts))


def backup(proj: Path, dest_root: Path, name: str) -> tuple[int, int, list[str]]:
    """Trả về (số file chép mới, số file giữ nguyên, danh sách lỗi)."""
    target = dest_root / name / "Ho-So"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    copied, same, errors = 0, 0, []
    for f in project_files(proj):
        rel = f.relative_to(proj)
        t = target / rel
        src_hash = sha256_file(f)
        if t.exists():
            if t.stat().st_size == f.stat().st_size and sha256_file(t) == src_hash:
                same += 1
                continue
            old = target / "_ban-cu" / stamp / rel  # không ghi đè mất bản cũ
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(t, old)
        t.parent.mkdir(parents=True, exist_ok=True)
        tmp = t.with_name(t.name + ".dang-copy")
        shutil.copy2(f, tmp)
        if sha256_file(tmp) != src_hash:
            tmp.unlink()
            errors.append(rel.as_posix())
            continue
        tmp.replace(t)
        copied += 1
    return copied, same, errors


def backup_all(proj: Path, dests: list[Path], quiet: bool = False) -> bool:
    name = load_project(proj)["ten"]
    ok = True
    for d in dests:
        if not d.is_dir():
            print(f"⚠️  Bỏ qua {d}: không thấy (ổ đã cắm chưa?)")
            ok = False
            continue
        copied, same, errors = backup(proj, d, name)
        ok &= not errors
        if errors:
            print(f"❌ {d}: {len(errors)} file chép lỗi checksum: {', '.join(errors[:5])}")
        elif not quiet or copied:
            print(f"✅ Hồ sơ → {d / name / 'Ho-So'}: {copied} file mới/đổi, {same} giữ nguyên")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    ap.add_argument("--dich", required=True, nargs="+", help="Các ổ đích (cùng ổ với footage)")
    a = ap.parse_args()
    proj = Path(a.du_an)
    if not proj.is_dir():
        die(f"Không thấy dự án: {proj}")
    dests = [Path(d).expanduser() for d in a.dich]
    if not backup_all(proj, dests):
        die("Sao lưu hồ sơ CHƯA đầy đủ. Kiểm tra ổ rồi chạy lại.", 2)
    print("🟢 Hồ sơ dự án đã có bản sao ngoài laptop.")


if __name__ == "__main__":
    main()
