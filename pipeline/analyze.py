#!/usr/bin/env python3
"""Phân tích proxy theo tín hiệu của công thức ngách, rồi gợi ý đoạn nên chọn.

Tín hiệu:
  canh_cat     thời điểm chuyển cảnh            (FFmpeg)
  chuyen_dong  đoạn nhiều chuyển động           (FFmpeg)
  do_on        đoạn âm thanh to: vỗ tay, hò reo (FFmpeg)
  loi_noi      chép lời có mốc thời gian        (cần faster-whisper hoặc openai-whisper)
  beat         nhịp nhạc                        (cần librosa)

Kết quả:
  <du-an>/analysis/<file>.json   chi tiết từng file
  <du-an>/goi-y-canh.csv         danh sách đoạn gợi ý, xếp theo điểm (đầu vào cho công đoạn Chọn cảnh)

Ví dụ:
    python3 pipeline/analyze.py --du-an projects/2026-12_Gala --media /Volumes/MASTER_1/2026-12_Gala
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

from common import VIDEO_EXT, clip_id, die, has_audio, media_files, need, probe, project_recipe

PTS = re.compile(r"pts_time:([\d.]+)")
SCENE = re.compile(r"lavfi\.scene_score=([\d.]+)")
LOUD = re.compile(r"lavfi\.r128\.M=(-?[\d.]+|-inf)")

# Trọng số khi xếp hạng gợi ý. Chỉnh ở đây khi công thức cần.
WEIGHTS = {"do_on": 1.0, "chuyen_dong": 0.8, "loi_noi": 0.6}


def _ffmpeg_metadata(path: Path, filters: list[str], pattern: re.Pattern) -> list[tuple[float, float]]:
    """Chạy FFmpeg với filter in metadata, trả về [(thời_điểm, giá_trị)]."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), *filters, "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    points, t = [], None
    for line in out.splitlines():
        if m := PTS.search(line):
            t = float(m.group(1))
        elif (m := pattern.search(line)) and t is not None:
            v = m.group(1)
            points.append((t, -120.0 if v == "-inf" else float(v)))
    return points


def per_second(points: list[tuple[float, float]], agg=max) -> dict[int, float]:
    buckets = defaultdict(list)
    for t, v in points:
        buckets[int(t)].append(v)
    return {s: agg(vs) for s, vs in buckets.items()}


def segments_above(series: dict[int, float], threshold: float, min_len: int = 1, pad: int = 1) -> list[dict]:
    """Gộp các giây vượt ngưỡng thành đoạn liên tục [start, end]."""
    secs = sorted(s for s, v in series.items() if v >= threshold)
    segs, start, prev = [], None, None
    for s in secs + [None]:
        if start is None:
            start = prev = s
            continue
        if s is not None and s - prev <= 1:
            prev = s
            continue
        if prev - start + 1 >= min_len:
            peak = max(series[x] for x in range(start, prev + 1) if x in series)
            segs.append({"start": max(0, start - pad), "end": prev + 1 + pad, "peak": round(peak, 3)})
        start = prev = s
    merged = []  # gộp các đoạn chồng lên nhau sau khi nới biên
    for seg in segs:
        if merged and seg["start"] <= merged[-1]["end"]:
            merged[-1]["end"] = max(merged[-1]["end"], seg["end"])
            merged[-1]["peak"] = max(merged[-1]["peak"], seg["peak"])
        else:
            merged.append(seg)
    return merged


def analyze_scenes(path: Path) -> tuple[list[float], list[dict]]:
    pts = _ffmpeg_metadata(path, ["-an", "-vf", "scale=320:-2,select='gte(scene,0)',metadata=print:file=-"], SCENE)
    cuts, last = [], -1.0
    for t, v in pts:
        if v > 0.35 and t - last > 0.5:
            cuts.append(round(t, 2))
            last = t
    motion = per_second(pts, statistics.mean)
    if len(motion) < 3:
        return cuts, []
    thr = statistics.quantiles(motion.values(), n=4)[2]  # top 25% chuyển động
    return cuts, segments_above(motion, max(thr, 0.02), min_len=2)


def analyze_loudness(path: Path) -> list[dict]:
    pts = _ffmpeg_metadata(path, ["-vn", "-af", "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-"], LOUD)
    loud = per_second(pts, max)
    loud = {s: v for s, v in loud.items() if v > -70}
    if len(loud) < 3:
        return []
    thr = statistics.median(loud.values()) + 6  # to hơn mức nền 6 LU
    return segments_above(loud, thr)


_MODELS: dict = {}  # nạp model Whisper một lần cho cả lô, không nạp lại cho từng file


def analyze_speech(path: Path) -> list[dict] | str:
    """Chép lời. Thử faster-whisper trước, lỗi (chưa cài, không tải được model) thì thử openai-whisper.

    Đổi model bằng biến môi trường WHISPER_MODEL (small, medium, large-v3). Mặc định: small.
    Đổi ngôn ngữ bằng WHISPER_LANG (mặc định: vi).
    """
    def keep(no_speech: float, logprob: float) -> bool:
        # Whisper hay "bịa lời" trên nhạc/tiếng ồn: bỏ đoạn nó tự đánh giá là không có giọng hoặc không chắc
        return not (no_speech > 0.6 or logprob < -1.0)

    size = os.environ.get("WHISPER_MODEL", "small")
    lang = os.environ.get("WHISPER_LANG", "vi")
    errors = []
    try:
        from faster_whisper import WhisperModel
        key = ("fw", size)
        if key not in _MODELS:
            _MODELS[key] = WhisperModel(size, compute_type="int8")
        segs, _ = _MODELS[key].transcribe(str(path), language=lang)
        return [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
                for s in segs if keep(s.no_speech_prob, s.avg_logprob)]
    except Exception as e:  # chưa cài, mạng chặn tải model...
        errors.append(f"faster-whisper: {type(e).__name__}")
    try:
        import whisper
        key = ("ow", size)
        if key not in _MODELS:
            _MODELS[key] = whisper.load_model(size)
        res = _MODELS[key].transcribe(str(path), language=lang, fp16=False)
        return [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()}
                for s in res["segments"] if keep(s["no_speech_prob"], s["avg_logprob"])]
    except Exception as e:
        errors.append(f"openai-whisper: {type(e).__name__}")
    return "BO_QUA: " + "; ".join(errors)


def analyze_beats(path: Path) -> list[float] | str:
    try:
        import librosa
    except ImportError:
        return "BO_QUA: chưa cài librosa"
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "a.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "22050", str(wav)],
                       check=True)
        y, sr = librosa.load(str(wav), sr=22050)
        _, frames = librosa.beat.beat_track(y=y, sr=sr)
        return [round(float(t), 3) for t in librosa.frames_to_time(frames, sr=sr)]


def analyze_file(path: Path, signals: list[str], cid: str) -> dict:
    info = probe(path)
    result = {"clip": cid, "file": path.name, "duong_dan": str(path), "tin_hieu": signals}
    if "canh_cat" in signals or "chuyen_dong" in signals:
        cuts, motion = analyze_scenes(path)
        if "canh_cat" in signals:
            result["canh_cat"] = cuts
        if "chuyen_dong" in signals:
            result["chuyen_dong"] = motion
    if has_audio(info):
        if "do_on" in signals:
            result["do_on"] = analyze_loudness(path)
        if "loi_noi" in signals:
            result["loi_noi"] = analyze_speech(path)
        if "beat" in signals:
            result["beat"] = analyze_beats(path)
    return result


def suggestions(results: list[dict]) -> list[dict]:
    rows = []
    for r in results:
        for sig, w in WEIGHTS.items():
            segs = r.get(sig)
            if not isinstance(segs, list):
                continue
            for s in segs:
                if sig == "loi_noi":
                    score, note = w * 0.5, s["text"][:80]
                elif sig == "do_on":
                    score, note = w * (1 + (s["peak"] + 70) / 70), f"âm thanh đỉnh {s['peak']} LUFS"
                else:
                    score, note = w * (1 + s["peak"] * 5), f"chuyển động {s['peak']}"
                rows.append({"file": r.get("clip", r["file"]), "bat_dau": s["start"], "ket_thuc": s["end"],
                             "ly_do": sig, "ghi_chu": note, "diem": round(score, 3)})
    return sorted(rows, key=lambda x: -x["diem"])


def analyze_all(project: Path, media: Path) -> None:
    need("ffmpeg")
    recipe = project_recipe(project)
    signals = recipe.get("tin_hieu", [])
    src_dir = media / "09_Proxy"
    if not src_dir.is_dir() or not media_files(src_dir, VIDEO_EXT):
        print("ℹ️  Chưa có proxy, phân tích trực tiếp trên 01_Raw (chậm hơn).")
        src_dir = media / "01_Raw"
    files = media_files(src_dir, VIDEO_EXT)
    if not files:
        die(f"Không có video trong {src_dir}")

    out_dir = project / "analysis"
    out_dir.mkdir(exist_ok=True)
    results = []
    for f in files:
        cid = clip_id(f.relative_to(src_dir))
        out = out_dir / f"{cid}.json"
        if out.exists():
            old = json.loads(out.read_text(encoding="utf-8"))
            if old.get("tin_hieu") == signals:  # công thức đổi tín hiệu thì phân tích lại
                results.append(old)
                continue
        print(f"🔎 Phân tích ({', '.join(signals)}): {cid}")
        r = analyze_file(f, signals, cid)
        out.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
        results.append(r)

    rows = suggestions(results)
    with (project / "goi-y-canh.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "bat_dau", "ket_thuc", "ly_do", "ghi_chu", "diem"])
        w.writeheader()
        w.writerows(rows)
    print(f"✅ Phân tích xong {len(results)} file. Gợi ý: {len(rows)} đoạn → {project / 'goi-y-canh.csv'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--du-an", required=True)
    ap.add_argument("--media", required=True)
    a = ap.parse_args()
    analyze_all(Path(a.du_an), Path(a.media))


if __name__ == "__main__":
    main()
