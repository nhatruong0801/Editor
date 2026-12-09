#!/usr/bin/env python3
"""Dựng bản thô từ danh sách đoạn đã chọn: cắt, nối, đổi tỉ lệ khung, gắn phụ đề, chuẩn âm lượng.

Đầu vào: một file CSV có các cột
    clip      tên clip đầu ra (ví dụ 1, 2, Hook-CEO). Dòng để trống cột này = không dùng
    file      tên file nguồn (tên trong 01_Raw hoặc 09_Proxy, có hoặc không có _proxy/đuôi file)
    bat_dau   giây bắt đầu
    ket_thuc  giây kết thúc
    thu_tu    (tùy chọn) thứ tự trong clip; không có thì theo thứ tự dòng

Cách có file này nhanh nhất: chạy xuat_loi.py → mở loi-thoai/tat-ca-cau.csv → điền cột clip cho câu muốn dùng.

Kết quả: 03_Review/<Du-An>_<Clip>_<WxH>_vNN.mp4 — đây là BẢN THÔ. Màu, nhạc, đồ họa, nhịp tinh chỉnh
vẫn do editor làm trong phần mềm dựng. Khung được cắt giữa: phải xem lại để không cắt mất mặt người.

Ví dụ:
    python3 pipeline/dung_tho.py --du-an projects/2026-12_Phong-van-CEO \\
        --media /Volumes/MASTER_1/2026-12_Phong-van-CEO \\
        --danh-sach projects/2026-12_Phong-van-CEO/loi-thoai/tat-ca-cau.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path

from common import (VIDEO_EXT, die, has_audio, load_project, load_recipe, media_files, need,
                    probe, run, slugify)

FORMATS = {"9x16": (1080, 1920), "16x9": (1920, 1080), "4x5": (1080, 1350), "1x1": (1080, 1080)}
SUB_STYLE = {
    "9x16": "FontName=Arial,FontSize=13,Bold=1,Outline=2,Shadow=0,MarginV=70,Alignment=2",
    "default": "FontName=Arial,FontSize=18,Bold=1,Outline=2,Shadow=0,MarginV=30,Alignment=2",
}


def size_for(fmt: str) -> tuple[int, int]:
    if fmt in FORMATS:
        return FORMATS[fmt]
    w, h = (int(x) for x in fmt.split("x"))
    scale = 1080 / min(w, h)
    return int(w * scale) // 2 * 2, int(h * scale) // 2 * 2


def reframe_filter(w: int, h: int) -> str:
    ar = w / h
    return (f"crop='if(gt(iw/ih,{ar}),ih*{ar},iw)':'if(gt(iw/ih,{ar}),ih,iw/{ar})',"
            f"scale={w}:{h},setsar=1")


def find_source(media: Path, name: str) -> Path:
    stem = Path(name).stem.removesuffix("_proxy")
    proxy = list((media / "09_Proxy").rglob(f"{stem}_proxy.mov"))
    if proxy:
        return proxy[0]  # proxy có tiếng đã ghép (nếu có) và frame rate cố định
    raw = [p for p in media_files(media / "01_Raw", VIDEO_EXT) if p.stem == stem]
    if raw:
        return raw[0]
    die(f"Không tìm thấy file nguồn '{name}' trong 09_Proxy hoặc 01_Raw")


def load_transcript(project: Path, src: Path) -> list[dict]:
    stem = src.stem if src.stem.endswith("_proxy") else f"{src.stem}_proxy"
    for cand in (project / "analysis" / f"{stem}.json", project / "analysis" / f"{src.stem}.json"):
        if cand.exists():
            segs = json.loads(cand.read_text(encoding="utf-8")).get("loi_noi")
            return segs if isinstance(segs, list) else []
    return []


def srt_time(sec: float) -> str:
    ms = int(round(max(sec, 0) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def next_version(folder: Path, base: str) -> Path:
    used = [int(m.group(1)) for p in folder.glob(f"{base}_v*.mp4")
            if (m := re.search(r"_v(\d+)\.mp4$", p.name))]
    return folder / f"{base}_v{(max(used) + 1) if used else 1:02}.mp4"


def normalize_audio(src: Path, target: float, out: Path, tries: int = 3) -> Path:
    """Chuẩn âm lượng: đo → bù đúng phần thiếu → chặn đỉnh → đo lại, lặp tối đa 3 lần.

    Dùng cùng cách đo với qc.py nên bản thô luôn qua được tiêu chí âm lượng.
    """
    from qc import loudness
    level, _ = loudness(src)
    if level is None or level < -70:  # im lặng: không tăng âm lượng
        gain = 0.0
    else:
        gain = target - level
    limit = 10 ** (-2.0 / 20)  # chặn đỉnh -2 dBFS, chừa chỗ cho True Peak
    for _ in range(tries):
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vn",
             "-af", f"volume={gain:.2f}dB,alimiter=limit={limit:.4f}:level=false:attack=5:release=50,aresample=48000",
             "-c:a", "aac", "-b:a", "192k", str(out)])
        got, _ = loudness(out)
        if got is None or level is None or level < -70 or abs(got - target) <= 0.5:
            break
        gain += target - got
    return out


def build_clip(name: str, segs: list[dict], project: Path, media: Path, fmt: str,
               target_lufs: float, subtitles: bool, tmp: Path) -> tuple[Path, float]:
    w, h = size_for(fmt)
    vf = f"{reframe_filter(w, h)},fps=30,format=yuv420p"
    parts, srt, t_line = [], [], 0.0

    for i, seg in enumerate(segs):
        src = find_source(media, seg["file"])
        start, end = float(seg["bat_dau"]), float(seg["ket_thuc"])
        dur = end - start
        if dur <= 0.05:
            continue
        out = tmp / f"{name}_{i:03}.mkv"
        fade = f"afade=t=in:d=0.03,afade=t=out:st={max(dur - 0.03, 0):.3f}:d=0.03"
        if has_audio(probe(src)):
            cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                   "-map", "0:v:0", "-map", "0:a:0", "-vf", vf, "-af", f"aresample=48000,{fade}"]
        else:
            cmd = ["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
                   "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                   "-map", "0:v:0", "-map", "1:a:0", "-vf", vf]
        run(cmd + ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                   "-c:a", "pcm_s16le", "-ac", "2", str(out)])
        parts.append(out)
        real = float(probe(out)["format"]["duration"])

        for s in load_transcript(project, src):  # phụ đề: lấy phần lời nằm trong đoạn đã cắt
            a, b = max(s["start"], start), min(s["end"], end)
            if b - a > 0.2:
                srt.append((t_line + a - start, t_line + b - start, s["text"]))
        t_line += real

    if not parts:
        die(f"Clip '{name}' không có đoạn hợp lệ")

    concat = tmp / f"{name}_concat.mkv"
    lst = tmp / f"{name}.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(concat)])

    vf_final = "null"
    if subtitles and srt:
        srt_path = tmp / f"{name}.srt"
        srt_path.write_text("\n".join(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n"
                                      for i, (a, b, t) in enumerate(srt, 1)), encoding="utf-8")
        style = SUB_STYLE.get(fmt, SUB_STYLE["default"])
        esc = str(srt_path).replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
        vf_final = f"subtitles='{esc}':force_style='{style}'"

    cfg = load_project(project)
    du_an = slugify(re.sub(r"^\d{4}-\d{2}_", "", cfg["ten"]))
    clip_name = slugify(name)
    clip_name = f"Clip-{clip_name}" if clip_name.isdigit() else clip_name
    out_dir = media / "03_Review"
    out_dir.mkdir(exist_ok=True)
    out = next_version(out_dir, f"{du_an}_{clip_name}_{fmt}")

    video = tmp / f"{name}_video.mp4"  # hình + phụ đề
    run(["ffmpeg", "-y", "-v", "error", "-i", str(concat), "-map", "0:v:0", "-vf", vf_final,
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p",
         str(video)])
    audio = normalize_audio(concat, target_lufs, tmp / f"{name}_audio.m4a")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
         "-c", "copy", "-shortest", "-movflags", "+faststart", str(out)])
    return out, t_line


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    ap.add_argument("--media", required=True)
    ap.add_argument("--danh-sach", required=True, help="CSV các đoạn đã chọn (cột clip, file, bat_dau, ket_thuc)")
    ap.add_argument("--ti-le", help="Tỉ lệ khung, ví dụ 9x16. Mặc định: định dạng đầu tiên trong công thức ngách")
    ap.add_argument("--khong-phu-de", action="store_true", help="Không gắn phụ đề")
    a = ap.parse_args()
    need("ffmpeg")

    project, media = Path(a.du_an), Path(a.media)
    recipe = load_recipe(load_project(project)["ngach"])
    fmt = a.ti_le or str((recipe.get("dinh_dang_xuat") or ["16x9"])[0])
    target = float(recipe.get("loudness_lufs", -14))
    lo, hi = (recipe.get("thoi_luong_giay") or [0, 10**6])[:2]

    with open(a.danh_sach, encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("clip") or "").strip()]
    if not rows:
        die("Danh sách không có dòng nào điền cột 'clip'.")
    groups = defaultdict(list)
    for idx, r in enumerate(rows):
        r["_order"] = float(r["thu_tu"]) if (r.get("thu_tu") or "").strip() else idx
        groups[r["clip"].strip()].append(r)

    print(f"✂️  Dựng {len(groups)} clip · tỉ lệ {fmt} · âm lượng {target} LUFS")
    with tempfile.TemporaryDirectory() as td:
        for name, segs in groups.items():
            segs.sort(key=lambda r: r["_order"])
            out, dur = build_clip(name, segs, project, media, fmt, target, not a.khong_phu_de, Path(td))
            warn = "" if lo <= dur <= hi else f"  ⚠️ thời lượng ngoài khoảng {lo}–{hi}s của công thức"
            print(f"   ✅ {out.name}  ({len(segs)} đoạn, {dur:.1f}s){warn}")

    print("\nĐây là BẢN THÔ, khung được cắt giữa. Xem lại để chắc không cắt mất mặt người.")
    print(f"Kiểm tra: python3 pipeline/qc.py --du-an {project} {media / '03_Review'}/*.mp4")


if __name__ == "__main__":
    main()
