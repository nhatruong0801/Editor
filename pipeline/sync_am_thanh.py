#!/usr/bin/env python3
"""Ghép âm thanh thu riêng (micro cài áo, máy ghi âm) với video bằng cách so khớp sóng âm.

Cách dùng: nhập file ghi âm bằng ingest.py với --may AUDIO (vào 01_Raw/D<n>/CAM-AUDIO/).
Script tự tìm file ghi âm khớp với từng video, tính độ lệch, rồi thay tiếng micro máy quay
trong PROXY bằng tiếng micro tốt. File gốc không bị đụng tới.

Lợi ích: dựng trên proxy có tiếng rõ, và Whisper chép lời chính xác hơn nhiều.

LƯU Ý khi xuất bản cuối: nối lại proxy với file gốc (relink) sẽ trả về tiếng micro máy quay.
Khi đó ghép tiếng micro tốt trong phần mềm dựng (Premiere: Synchronize > Audio; Resolve: Auto Sync Audio),
hoặc dùng độ lệch đã ghi trong sync-am-thanh.csv.

Kết quả: <du-an>/sync-am-thanh.csv (video, file âm thanh, độ lệch, độ tin cậy).

Ví dụ:
    python3 pipeline/sync_am_thanh.py --du-an projects/2026-12_Phong-van-CEO \\
        --media /Volumes/MASTER_1/2026-12_Phong-van-CEO
"""
from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path

from common import AUDIO_EXT, VIDEO_EXT, clip_id, die, media_files, need, run

RATE = 8000        # tần số lấy mẫu khi so khớp
ENV_RATE = 100     # độ phân giải đường bao âm lượng: 10ms
MAX_VIDEO_SEC = 600
MIN_CONFIDENCE = 0.5  # hệ số tương quan tối thiểu để ghép


def envelope(path: Path, max_sec: float | None = None):
    """Đường bao âm lượng 100 mẫu/giây, chuẩn hóa. Hai micro khác nhau vẫn có đường bao giống nhau."""
    import numpy as np
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(RATE)]
    if max_sec:
        cmd += ["-t", str(max_sec)]
    cmd += ["-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.abs(np.frombuffer(raw, dtype=np.int16).astype(np.float32))
    step = RATE // ENV_RATE
    x = x[: len(x) // step * step].reshape(-1, step).mean(axis=1)
    x = np.log1p(x)
    return (x - x.mean()) / (x.std() + 1e-9)


def find_offset(video_env, audio_env) -> tuple[float, float]:
    """Trả về (offset giây, độ khớp 0–1). Thời điểm t trong video = t + offset trong file âm thanh.

    Độ khớp là hệ số tương quan trên đoạn hai nguồn chồng lên nhau: 1 = giống hệt, ~0 = không liên quan.
    """
    import numpy as np
    n = len(video_env) + len(audio_env)
    size = 1 << (n - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(audio_env, size) * np.conj(np.fft.rfft(video_env, size)), size)
    corr = np.concatenate([corr[-(len(video_env) - 1):], corr[: len(audio_env)]])
    lags = np.arange(-(len(video_env) - 1), len(audio_env))
    # chỉ xét các vị trí chồng lên nhau ít nhất một nửa video, tránh khớp nhầm ở mép
    min_overlap = len(video_env) // 2
    overlap = np.minimum(len(audio_env), lags + len(video_env)) - np.maximum(0, lags)
    corr = np.where(overlap >= min_overlap, corr / np.maximum(overlap, 1), -np.inf)
    lag = int(lags[int(np.argmax(corr))])
    v0, a0 = max(0, -lag), max(0, lag)
    m = min(len(video_env) - v0, len(audio_env) - a0)
    r = float(np.corrcoef(video_env[v0:v0 + m], audio_env[a0:a0 + m])[0, 1])
    return lag / ENV_RATE, r


def replace_audio(proxy: Path, audio: Path, offset: float) -> None:
    tmp = proxy.with_suffix(".sync.tmp.mov")
    a_in = ["-ss", f"{offset:.3f}", "-i", str(audio)] if offset >= 0 else \
           ["-itsoffset", f"{-offset:.3f}", "-i", str(audio)]
    run(["ffmpeg", "-y", "-v", "error", "-i", str(proxy), *a_in,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "pcm_s16le",
         "-af", "apad", "-shortest", str(tmp)])
    tmp.replace(proxy)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    ap.add_argument("--media", required=True)
    a = ap.parse_args()
    need("ffmpeg")
    import importlib.util
    if importlib.util.find_spec("numpy") is None:
        die("Cần numpy: pip install numpy")

    project, media = Path(a.du_an), Path(a.media)
    raw, proxy_root = media / "01_Raw", media / "09_Proxy"
    audios = [p for p in media_files(raw, AUDIO_EXT)]
    if not audios:
        die("Không có file ghi âm riêng trong 01_Raw. Nhập bằng ingest.py --may AUDIO.")
    proxies = media_files(proxy_root, VIDEO_EXT)
    if not proxies:
        die("Chưa có proxy. Chạy pipeline/proxy.py trước.")

    log_path = project / "sync-am-thanh.csv"
    done = set()
    if log_path.exists():
        with log_path.open(encoding="utf-8") as fh:
            done = {r["video"] for r in csv.DictReader(fh) if r["ket_qua"] == "DA_GHEP"}

    print(f"🎧 {len(audios)} file ghi âm, {len(proxies)} proxy video")
    audio_envs = {p: envelope(p) for p in audios}
    rows = []
    for pv in proxies:
        cid = clip_id(pv.relative_to(proxy_root))
        if cid in done:
            continue
        venv = envelope(pv, MAX_VIDEO_SEC)
        if len(venv) < ENV_RATE * 2:
            continue
        best = max(((au, *find_offset(venv, aenv)) for au, aenv in audio_envs.items()), key=lambda r: r[2])
        audio, offset, conf = best
        if conf >= MIN_CONFIDENCE:
            replace_audio(pv, audio, offset)
            result = "DA_GHEP"
            print(f"   ✅ {cid} ← {audio.name}  lệch {offset:+.2f}s  (độ khớp {conf:.2f})")
            stale = project / "analysis" / f"{cid}.json"
            stale.unlink(missing_ok=True)  # phân tích lại với tiếng tốt
        else:
            result = "KHONG_KHOP"
            print(f"   ⚪ {cid}: không tìm thấy file ghi âm khớp (độ khớp cao nhất {conf:.2f})")
        rows.append({"video": cid, "am_thanh": str(audio.relative_to(raw)), "do_lech_giay": round(offset, 3),
                     "tin_cay": round(conf, 2), "ket_qua": result})

    new = not log_path.exists()
    with log_path.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["video", "am_thanh", "do_lech_giay", "tin_cay", "ket_qua"])
        if new:
            w.writeheader()
        w.writerows(rows)
    ghep = sum(r["ket_qua"] == "DA_GHEP" for r in rows)
    print(f"✅ Ghép {ghep}/{len(rows)} video. Log: {log_path}")
    if ghep:
        print("   Chạy lại run.py --bo-proxy để phân tích và chép lời với tiếng mới.")


if __name__ == "__main__":
    main()
