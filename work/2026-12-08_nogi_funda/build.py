#!/usr/bin/env python3
"""Dựng short 9:16 interview An (6M0A4528) — buổi 2026-12-08 NoGi Funda.
Cấu trúc: hook 3s -> intro -> Q&A -> clip lẻ + nhạc -> end ảnh tập thể.
"""
import json, os, subprocess, wave
import numpy as np

W = os.path.dirname(os.path.abspath(__file__))
SRC = f"{W}/src"
TMP = f"{W}/tmp"; os.makedirs(TMP, exist_ok=True)
OUT = f"{W}/out"; os.makedirs(OUT, exist_ok=True)
IV = f"{SRC}/6M0A4528.MOV"
FONT = "Inter Display"
VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30000/1001"]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def run(cmd):
    subprocess.run(cmd, check=True)

# --- 1. Interview segments (source in/out), zoom alternates to hide jump cuts
SEGS = [  # (in, out, zoom, top_label)
    (35.15, 38.10, 1.12, "Vì sao An ở lại?"),            # HOOK
    (45.70, 47.60, 1.00, None),                           # intro
    (11.70, 16.35, 1.00, "Lần đầu đến phòng tập?"),
    (19.30, 22.20, 1.10, "Lần đầu đến phòng tập?"),
    (22.95, 23.80, 1.00, "Lần đầu đến phòng tập?"),
    (24.55, 25.95, 1.10, "Lần đầu đến phòng tập?"),
    (30.45, 33.95, 1.00, "Điều gì giữ An ở lại?"),
    (34.95, 40.75, 1.10, "Điều gì giữ An ở lại?"),
]
# --- 2. B-roll (clip, start, dur)
BROLL = [("6M0A4471", 8.5, 2.2), ("6M0A4416", 4.0, 1.8), ("6M0A4444", 5.5, 2.0),
         ("6M0A4473", 17.0, 2.0), ("6M0A4417", 7.0, 1.8), ("6M0A4486", 8.5, 2.0),
         ("6M0A4470", 2.5, 2.0), ("6M0A4467", 5.5, 2.2)]
END_DUR = 3.5
from PIL import Image, ImageOps
END_PHOTO = f"{TMP}/end_photo.jpg"
ImageOps.exif_transpose(Image.open(f"{SRC}/6M0A4527.JPG")).save(END_PHOTO, quality=95)

def vert(zoom):
    h = int(1920 * zoom); w = int(h * 16 / 9) // 2 * 2
    return f"scale={w}:{h},crop=1080:1920:(iw-1080)/2:(ih-1920)/2,setsar=1"

parts = []
for i, (a, b, z, _) in enumerate(SEGS):
    p = f"{TMP}/iv{i}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", IV,
         "-vf", vert(z), "-af", "afade=t=in:d=0.03,areverse,afade=t=in:d=0.03,areverse",
         *VENC, *AENC, p]); parts.append(p)
for i, (c, s, d) in enumerate(BROLL):
    p = f"{TMP}/br{i}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", f"{SRC}/{c}.MOV",
         "-vf", vert(1.0), "-af", "volume=0.15", *VENC, *AENC, p]); parts.append(p)
p = f"{TMP}/end.mp4"
n = int(END_DUR * 30)
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", END_PHOTO,
     "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(END_DUR),
     "-vf", f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.04*on/{n}':d={n}:s=1080x1920:fps=30000/1001,fade=t=out:st={END_DUR-0.6}:d=0.6",
     *VENC, *AENC, "-shortest", p]); parts.append(p)

with open(f"{TMP}/list.txt", "w") as f:
    f.writelines(f"file '{x}'\n" for x in parts)
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/cut.mp4"])

iv_len = sum(b - a for a, b, *_ in SEGS)
br_len = sum(d for *_, d in BROLL)
total = iv_len + br_len + END_DUR

# --- 3. Subtitles (≤4 words, word-level timing remapped to the cut)
words = [w for s in json.load(open(f"{W}/iv.json"))["segments"] for w in s["words"]]
def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
PHRASES = [  # cụm nghĩa, mỗi cụm ≤4 chữ (số chữ / cụm)
    [2, 4, 2, 4],             # mình thấy | môi trường ở đây | chuyên nghiệp | mọi người hòa đồng
    [3, 3, 2],                # Mình là An | mình đến từ | Hà Nội
    [4, 3, 3],                # Lần đầu mình biết | đến phòng tập | là qua Facebook
    [3, 2, 4],                # trước buổi tập | đầu tiên | mình lo nhất là
    [2, 3],                   # không biết | có theo được
    [2, 3, 3],                # giáo trình | và bài tập | ở đây không
    [4, 4, 3, 3],             # Điều mà làm cho | mình muốn ở lại | tập đến tận | bây giờ là
    [3, 4, 2, 4, 4, 4],       # vì mình thấy | môi trường ở đây | chuyên nghiệp | mọi người hòa đồng | ai cũng có thể | tập được ở đây
]
events, off = [], 0.0
for (a, b, _, label), sizes in zip(SEGS, PHRASES):
    ws = [w for w in words if w["start"] >= a - 0.05 and w["start"] < b]
    assert len(ws) == sum(sizes), (a, [w["word"] for w in ws], sizes)
    k, segev = 0, []
    for n in sizes:
        ch = ws[k:k + n]; k += n
        st = max(ch[0]["start"] - a - 0.05, 0) + off
        en = min(ch[-1]["end"] - a + 0.25, b - a) + off
        txt = " ".join(w["word"].strip() for w in ch).rstrip(".,")
        segev.append([st, en, "Sub", txt.upper()])
    for i in range(len(segev) - 1):
        segev[i][1] = min(segev[i][1], segev[i + 1][0])
    events += [tuple(e) for e in segev]
    if label:
        events.append((off, off + (b - a), "Label", label))
    off += b - a
# lower third on intro
i0 = SEGS[0][1] - SEGS[0][0]
events.append((i0, i0 + SEGS[1][1] - SEGS[1][0], "Name", "AN · HÀ NỘI"))
# merge consecutive identical labels
ev2 = []
for e in sorted(events, key=lambda e: (e[2], e[0])):
    if ev2 and ev2[-1][2] == e[2] == "Label" and ev2[-1][3] == e[3] and abs(ev2[-1][1] - e[0]) < 0.05:
        ev2[-1] = (ev2[-1][0], e[1], "Label", e[3])
    else:
        ev2.append(e)
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{FONT} Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,60,60,560,1
Style: Label,{FONT} ExtraBold,72,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,18,0,8,80,80,260,1
Style: Name,{FONT} Black,64,&H0000D7FF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,5,2,1,70,70,760,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for st, en, sty, txt in sorted(ev2):
    pop = r"{\fad(60,0)\t(0,90,\fscx108\fscy108)\t(90,160,\fscx100\fscy100)}" if sty == "Sub" else r"{\fad(120,120)}"
    ass += f"Dialogue: 0,{ts(st)},{ts(en)},{sty},,0,0,0,,{pop}{txt}\n"
open(f"{TMP}/subs.ass", "w").write(ass)

# --- 4. Placeholder music bed (synth, no vocals) — thay bằng nhạc từ thư viện khi có
sr, bpm = 48000, 96
beat = 60 / bpm
t = np.arange(int(sr * (total + 1))) / sr
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
mus = np.zeros_like(t)
bar = beat * 4
for k in range(int(len(t) / sr / bar) + 1):
    s0, s1 = int(k * bar * sr), int((k + 1) * bar * sr)
    tt = t[s0:s1] - t[s0]
    env = np.minimum(1, tt / 0.4) * np.exp(-tt / 3)
    for m in chords[k % 4]:
        f = 440 * 2 ** ((m - 69) / 12)
        mus[s0:s1] += 0.12 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt))
    fb = 440 * 2 ** ((chords[k % 4][0] - 12 - 69) / 12)
    mus[s0:s1] += 0.18 * np.exp(-tt / 1.5) * np.sin(2 * np.pi * fb * tt)
for q in np.arange(0, total + 1, beat):
    s0 = int(q * sr); n_ = int(0.25 * sr); tt = np.arange(n_) / sr
    if s0 + n_ > len(mus): break
    mus[s0:s0 + n_] += 0.5 * np.sin(2 * np.pi * (50 + 80 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
    h0 = int((q + beat / 2) * sr); hn = int(0.04 * sr)
    if h0 + hn < len(mus):
        mus[h0:h0 + hn] += 0.05 * np.random.randn(hn) * np.exp(-np.arange(hn) / hn * 5)
mus /= np.abs(mus).max() * 1.1
pcm = (np.stack([mus, mus], 1) * 32767).astype(np.int16)
with wave.open(f"{TMP}/music.wav", "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())

# --- 5. Mix: music low under voice (−22 dB), lên nhạc ở clip lẻ, fade cuối; −14 LUFS
vol = f"if(lt(t,{iv_len - 0.5}),0.08,if(lt(t,{iv_len}),0.08+(t-{iv_len - 0.5})/0.5*0.62,0.7))"
fc = (f"[1:a]atrim=0:{total},volume='{vol}':eval=frame,afade=t=out:st={total - 1.5}:d=1.5[m];"
      f"[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80[v];"
      f"[v][m]amix=inputs=2:normalize=0,loudnorm=I=-14.8:TP=-1.5:LRA=9[a];"
      f"[0:v]ass={TMP}/subs.ass[vo]")
run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/cut.mp4", "-i", f"{TMP}/music.wav",
     "-filter_complex", fc, "-map", "[vo]", "-map", "[a]", *VENC, *AENC, "-movflags", "+faststart",
     f"{OUT}/2026-12-08_NoGi_Funda_Interview_An_preview.mp4"])
print(f"total {total:.1f}s  (interview {iv_len:.1f}s, broll {br_len:.1f}s, end {END_DUR}s)")
