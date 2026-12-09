#!/usr/bin/env python3
"""Kiểm tra một máy đã sẵn sàng chạy pipeline chưa. Chạy trên mọi máy mới trước khi dùng.

Ví dụ:
    python3 pipeline/kiem_tra_may.py           # kiểm tra nhanh
    python3 pipeline/kiem_tra_may.py --day-du  # tải luôn model Whisper và chạy thử
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def line(ok: bool | None, name: str, detail: str) -> None:
    icon = {True: "✅", False: "❌", None: "🟡"}[ok]
    print(f"{icon} {name:<16} {detail}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--day-du", action="store_true", help="Tải model Whisper và chép lời thử")
    full = ap.parse_args().day_du
    required_ok = True

    v = sys.version_info
    ok = v >= (3, 10)
    required_ok &= ok
    line(ok, "Python", f"{v.major}.{v.minor}.{v.micro} (cần 3.10+)")

    for tool in ("ffmpeg", "ffprobe"):
        path = shutil.which(tool)
        required_ok &= bool(path)
        if path:
            ver = subprocess.run([tool, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
            line(True, tool, ver[:60])
        else:
            line(False, tool, "chưa cài (bắt buộc)")

    try:
        import faster_whisper
        line(True, "faster-whisper", f"{faster_whisper.__version__} — tín hiệu loi_noi dùng được")
    except ImportError:
        if importlib.util.find_spec("whisper"):
            line(True, "openai-whisper", "có — tín hiệu loi_noi dùng được")
        else:
            line(None, "whisper", "chưa cài — tín hiệu loi_noi sẽ bị bỏ qua (pip install faster-whisper)")

    line(bool(importlib.util.find_spec("numpy")), "numpy",
         "có — ghép âm thanh dùng được" if importlib.util.find_spec("numpy") else "chưa cài (pip install numpy)")
    try:
        import librosa
        line(True, "librosa", f"{librosa.__version__} — tín hiệu beat dùng được")
    except ImportError:
        line(None, "librosa", "chưa cài — tín hiệu beat sẽ bị bỏ qua (pip install librosa)")

    if full and shutil.which("ffmpeg"):
        try:
            from faster_whisper import WhisperModel
            print("\n⏳ Tải model Whisper 'small' (lần đầu khoảng 500MB) và chép lời thử...")
            with tempfile.TemporaryDirectory() as tmp:
                wav = Path(tmp) / "t.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=300:d=3", str(wav)],
                               check=True)
                segs, info = WhisperModel("small", compute_type="int8").transcribe(str(wav))
                list(segs)
            line(True, "Whisper model", "tải và chạy thử thành công")
        except ImportError:
            pass
        except Exception as e:  # mạng chặn, hết dung lượng...
            line(False, "Whisper model", f"lỗi: {e}")

    print("\n" + ("🟢 Máy sẵn sàng chạy pipeline." if required_ok else "🔴 Thiếu công cụ bắt buộc. Xem pipeline/README.md."))
    sys.exit(0 if required_ok else 1)


if __name__ == "__main__":
    main()
