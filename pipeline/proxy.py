#!/usr/bin/env python3
"""Tạo proxy 1080p (ProRes Proxy) cho mọi video trong 01_Raw để dựng mượt trên laptop.

Proxy GIỮ NGUYÊN TÊN và TIMECODE của file gốc, nằm trong 09_Proxy với cấu trúc thư mục y hệt 01_Raw,
để Premiere ("Attach Proxies") và Resolve ("Link Proxy Media") tự nối lại với file gốc khi xuất bản cuối.
Bỏ qua proxy/thumbnail do máy quay tự tạo (thư mục SUB, THMBNL...).

File đã có proxy sẽ được bỏ qua, nên chạy lại bao nhiêu lần cũng được.

Ví dụ:
    python3 pipeline/proxy.py --media /Volumes/MASTER_1/2026-12_Gala-Cuoi-Nam
"""
from __future__ import annotations

import argparse
from pathlib import Path

from common import VIDEO_EXT, die, frame_rate, media_files, need, probe, run


def proxy_path(media: Path, raw_file: Path) -> Path:
    rel = raw_file.relative_to(media / "01_Raw")
    return media / "09_Proxy" / rel.parent / f"{raw_file.stem}.mov"


def source_timecode(info: dict) -> str | None:
    tags = [info.get("format", {}).get("tags", {})] + [s.get("tags", {}) for s in info.get("streams", [])]
    for t in tags:
        for k, v in t.items():
            if k.lower() == "timecode" and v:
                return v
    return None


def make_proxy(src: Path, dst: Path, height: int = 1080) -> bool:
    """Tạo proxy. Video VFR được ép về frame rate cố định (CFR) để không lệch tiếng.

    Trả về True nếu file gốc là VFR.
    """
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.stem + ".dang-tao.mov")
    info = probe(src)
    fps, vfr = frame_rate(info)
    tc = source_timecode(info)
    cfr = ["-fps_mode", "cfr", "-r", f"{round(fps, 3)}"] if vfr and fps else []
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-map", "0:v:0", "-map", "0:a?", *cfr,
        "-vf", f"scale=-2:'min({height},ih)'",
        "-c:v", "prores_ks", "-profile:v", "0", "-pix_fmt", "yuv422p10le",
        "-c:a", "pcm_s16le",
        "-map_metadata", "0", *(["-timecode", tc] if tc else []),
        str(tmp),
    ])
    tmp.rename(dst)  # chỉ đổi tên khi xong, tránh proxy dở dang
    return vfr


def build_all(media: Path) -> list[Path]:
    need("ffmpeg")
    raw = media / "01_Raw"
    if not raw.is_dir():
        die(f"Không thấy {raw}")
    made, vfr_files = [], []
    for f in media_files(raw, VIDEO_EXT):
        dst = proxy_path(media, f)
        if dst.exists():
            continue
        print(f"🎞  Proxy: {f.name}")
        if make_proxy(f, dst):
            vfr_files.append(f.name)
            print("   ⚠️  File gốc là VFR (frame rate thay đổi) — proxy đã được ép về CFR.")
        made.append(dst)
    print(f"✅ Proxy xong: {len(made)} file mới.")
    if vfr_files:
        print(f"⚠️  {len(vfr_files)} file VFR. Dựng trên PROXY, không dựng thẳng trên file gốc, để tránh lệch tiếng.")
    return made


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--media", required=True, help="Thư mục media của dự án (chứa 01_Raw)")
    build_all(Path(ap.parse_args().media))


if __name__ == "__main__":
    main()
