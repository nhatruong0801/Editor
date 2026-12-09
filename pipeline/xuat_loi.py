#!/usr/bin/env python3
"""Xuất lời thoại đã chép (tín hiệu loi_noi) thành phụ đề và biên bản để chọn câu.

Chạy sau run.py / analyze.py. Kết quả nằm trong <du-an>/loi-thoai/:
  <file>.srt       phụ đề, kéo thẳng vào Premiere / Resolve / CapCut
  bien-ban.md      toàn bộ lời thoại kèm mốc thời gian, để đọc và đánh dấu câu hay (paper edit)

Ví dụ:
    python3 pipeline/xuat_loi.py --du-an projects/2026-12_Phong-Van-CEO
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import die


def ts(sec: float, sep: str = ",") -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02}{sep}{ms:03}"


def short(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    return f"{m:02}:{s:02}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    project = Path(ap.parse_args().du_an)

    files = sorted((project / "analysis").glob("*.json"))
    if not files:
        die("Chưa có kết quả phân tích. Chạy pipeline/run.py trước.")

    out_dir = project / "loi-thoai"
    out_dir.mkdir(exist_ok=True)
    md = ["# Biên bản lời thoại", "",
          "> Đọc, đánh dấu `[x]` câu muốn dùng. Mốc thời gian là phút:giây trong file gốc.", ""]
    count = 0

    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        segs = data.get("loi_noi")
        clip = Path(data["file"]).stem.removesuffix("_proxy")
        if not isinstance(segs, list):
            md += [f"## {clip}", "", f"_Không có lời thoại: {segs or 'ngách này không bật loi_noi'}_", ""]
            continue
        srt = [f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n" for i, s in enumerate(segs, 1)]
        (out_dir / f"{clip}.srt").write_text("\n".join(srt), encoding="utf-8")
        md += [f"## {clip}", ""]
        md += [f"- [ ] `{short(s['start'])}–{short(s['end'])}` {s['text']}" for s in segs]
        md.append("")
        count += 1

    (out_dir / "bien-ban.md").write_text("\n".join(md), encoding="utf-8")
    print(f"✅ Xuất lời thoại {count}/{len(files)} file → {out_dir}/")
    print("   Mở bien-ban.md để chọn câu, kéo file .srt vào phần mềm dựng để có phụ đề.")


if __name__ == "__main__":
    main()
