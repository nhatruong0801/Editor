#!/usr/bin/env python3
"""Cổng kiểm tra tự động trước khi giao (phần máy của playbook/checklist-giao-hang.md).

Kiểm tra: tên file, thời lượng, tỉ lệ khung, độ to âm thanh, đỉnh âm, khung đen.
Thoát với mã 1 nếu có file KHÔNG ĐẠT.

Ví dụ:
    python3 pipeline/qc.py --ngach event Gala-Cuoi-Nam_Recap-D2_16x9_v03.mp4
    python3 pipeline/qc.py --du-an projects/2026-12_Gala /Volumes/MASTER_1/2026-12_Gala/03_Review/*.mp4
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from common import duration, frame_rate, has_audio, load_recipe, need, probe, project_recipe, video_stream

NAME_RULE = re.compile(r"^[A-Za-z0-9-]+_[A-Za-z0-9-]+_(\d+)x(\d+)_v\d{2,}\.[A-Za-z0-9]+$")


def loudness(path: Path) -> tuple[float | None, float | None]:
    err = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    summary = err[err.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", summary)
    p = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summary)
    tp = None if not p else (-120.0 if p.group(1) == "-inf" else float(p.group(1)))
    return (float(i.group(1)) if i else None), tp


def black_gaps(path: Path, total: float) -> list[tuple[float, float]]:
    err = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-an", "-vf",
                          "blackdetect=d=0.5:pix_th=0.10", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    gaps = [(float(a), float(b)) for a, b in
            re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]
    # khung đen ở đầu (<0.5s) hoặc cuối (fade out) được phép
    return [(a, b) for a, b in gaps if a > 0.5 and b < total - 0.5]


def check(path: Path, recipe: dict) -> dict:
    checks = []

    def add(name, ok, detail):
        checks.append({"tieu_chi": name, "dat": bool(ok), "chi_tiet": detail})

    m = NAME_RULE.match(path.name)
    add("Tên file", m, "đúng quy tắc dat-ten.md" if m else "sai quy tắc: <Du-An>_<Loai>_<WxH>_vNN.ext")

    info = probe(path)
    total = duration(info)
    lo, hi = (recipe.get("thoi_luong_giay") or [0, 10**6])[:2]
    add("Thời lượng", lo <= total <= hi, f"{total:.1f}s (cho phép {lo}–{hi}s)")

    v = video_stream(info)
    if v:
        w, h = int(v["width"]), int(v["height"])
        formats = [str(f) for f in recipe.get("dinh_dang_xuat", [])]
        ratios = {f: int(f.split("x")[0]) / int(f.split("x")[1]) for f in formats if "x" in f}
        match = next((f for f, r in ratios.items() if abs(w / h - r) < 0.01), None)
        add("Tỉ lệ khung", match or not ratios, f"{w}x{h}" + (f" = {match}" if match else f", cần một trong {formats}"))
        if m:
            named = f"{m.group(1)}x{m.group(2)}"
            add("Tên khớp tỉ lệ", ratios.get(named) is None or abs(w / h - ratios[named]) < 0.01,
                f"tên ghi {named}, video {w}x{h}")
        codec = v.get("codec_name", "?")
        add("Codec video", codec in ("h264", "hevc"), f"{codec} (nền tảng mạng xã hội cần h264 hoặc hevc)")
        fps, vfr = frame_rate(info)
        add("Frame rate", 23 <= fps <= 60 and not vfr,
            f"{fps:.2f} fps" + (" — VFR, dễ lệch tiếng" if vfr else "") + " (cho phép 23–60, cố định)")
        try:
            kbps = int(v.get("bit_rate") or info["format"]["bit_rate"]) / 1000
        except (KeyError, ValueError, TypeError):
            kbps = 0
        # Chỉ bắt file xuất hỏng (bitrate quá thấp làm vỡ hình). Nội dung đơn giản nén tốt nên bitrate thấp là bình thường.
        need_kbps = 8000 if max(w, h) >= 3000 else 2000
        add("Bitrate", kbps >= need_kbps, f"{kbps / 1000:.1f} Mbps (tối thiểu {need_kbps / 1000:.0f} Mbps)")
        gaps = black_gaps(path, total)
        add("Khung đen giữa video", not gaps, "không có" if not gaps else f"{len(gaps)} đoạn: {gaps[:3]}")
    else:
        add("Có hình", False, "không tìm thấy luồng video")

    if has_audio(info):
        target = float(recipe.get("loudness_lufs", -14))
        i, tp = loudness(path)
        add("Độ to (Integrated)", i is not None and abs(i - target) <= 1,
            f"{i} LUFS (mục tiêu {target} ±1)")
        add("Đỉnh âm (True Peak)", tp is not None and tp <= -1, f"{tp} dBTP (tối đa -1)")
    else:
        add("Có âm thanh", False, "không có luồng âm thanh")

    return {"file": str(path), "dat": all(c["dat"] for c in checks), "kiem_tra": checks}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ngach", help="Tên công thức ngách")
    g.add_argument("--du-an", help="Thư mục dự án (đọc ngách từ du-an.yaml, lưu báo cáo vào đây)")
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    need("ffmpeg")

    project = Path(a.du_an) if a.du_an else None
    recipe = load_recipe(a.ngach) if a.ngach else project_recipe(project)

    reports, failed = [], 0
    for f in a.files:
        r = check(Path(f), recipe)
        reports.append(r)
        print(f"\n{'🟢 ĐẠT' if r['dat'] else '🔴 KHÔNG ĐẠT'}  {Path(f).name}")
        for c in r["kiem_tra"]:
            print(f"   {'✅' if c['dat'] else '❌'} {c['tieu_chi']}: {c['chi_tiet']}")
        failed += not r["dat"]

    if project:
        log = project / "so-lieu-qc.csv"  # số liệu cho pipeline/so_lieu.py
        new = not log.exists()
        with log.open("a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["thoi_gian", "file", "dat", "so_loi", "loi"])
            for r in reports:
                bad = [c["tieu_chi"] for c in r["kiem_tra"] if not c["dat"]]
                w.writerow([datetime.now().isoformat(timespec="seconds"), Path(r["file"]).name,
                            int(r["dat"]), len(bad), "; ".join(bad)])
        out = project / "qc" / f"qc_{datetime.now():%Y%m%d-%H%M%S}.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(reports, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nBáo cáo: {out}")

    print(f"\nTổng: {len(reports) - failed}/{len(reports)} đạt. "
          "Phần người kiểm tra: xem playbook/checklist-giao-hang.md")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
