"""Hàm dùng chung cho pipeline. Chỉ dùng thư viện chuẩn của Python + FFmpeg."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RECIPES = REPO / "recipes"

VIDEO_EXT = {".mp4", ".mov", ".mxf", ".mts", ".m2ts", ".avi", ".mkv", ".braw", ".r3d", ".crm"}
AUDIO_EXT = {".wav", ".mp3", ".aac", ".m4a", ".flac", ".bwf"}
MEDIA_EXT = VIDEO_EXT | AUDIO_EXT

# Rác hệ điều hành: không copy, không xử lý
JUNK_NAMES = {".DS_Store", "Thumbs.db", "desktop.ini"}
JUNK_DIRS = {".Spotlight-V100", ".Trashes", ".fseventsd", ".TemporaryItems", "System Volume Information"}
# Proxy/thumbnail do máy quay tự tạo: vẫn được BACKUP (copy nguyên thẻ) nhưng không xử lý như clip
CAMERA_SIDE_DIRS = {"SUB", "THMBNL", "PROXY", "Proxy", "proxy", "THUMB"}

# Cấu trúc thư mục media chuẩn cho mỗi dự án (trên ổ Master, NAS hoặc Drive)
MEDIA_DIRS = ["01_Raw", "02_Assets", "03_Review", "04_Final", "09_Proxy"]


def die(msg: str, code: int = 1) -> None:
    print(f"❌ {msg}", file=sys.stderr)
    sys.exit(code)


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        die(f"Thiếu công cụ '{tool}'. Cài FFmpeg rồi chạy lại.")
    return path


def slugify(text: str) -> str:
    """Bỏ dấu tiếng Việt, thay khoảng trắng và ký tự lạ bằng '-'."""
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9_]+", "-", text).strip("-")


# ---------- Công thức ngách ----------

def _parse_value(raw: str):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [_parse_value(x) for x in inner.split(",")] if inner else []
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        return raw


def parse_flat_yaml(text: str) -> dict:
    """Đọc YAML phẳng (mỗi dòng một khóa). Không cần cài PyYAML."""
    data = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        value = value.strip()
        if value[:1] in "\"'" and value:
            end = value.find(value[0], 1)  # giữ nguyên chuỗi trong ngoặc kép
            value = value[: end + 1] if end > 0 else value
        else:
            value = re.sub(r"\s+#.*$", "", value)  # bỏ chú thích cuối dòng
        data[key.strip()] = _parse_value(value)
    return data


def load_recipe(name: str) -> dict:
    path = RECIPES / f"{name}.yaml"
    if not path.exists():
        have = ", ".join(sorted(p.stem for p in RECIPES.glob("*.yaml") if not p.stem.startswith("_")))
        die(f"Không có công thức '{name}'. Hiện có: {have}")
    return parse_flat_yaml(path.read_text(encoding="utf-8"))


def project_recipe(project_dir: Path) -> dict:
    """Công thức của dự án. Mỗi dự án giữ BẢN SAO công thức tại lúc tạo (cong-thuc.yaml),
    để sửa công thức ngách sau này không làm thay đổi dự án cũ, và dự án cũ luôn làm lại được."""
    snap = project_dir / "cong-thuc.yaml"
    if snap.exists():
        return parse_flat_yaml(snap.read_text(encoding="utf-8"))
    return load_recipe(load_project(project_dir)["ngach"])


def load_project(project_dir: Path) -> dict:
    cfg = project_dir / "du-an.yaml"
    if not cfg.exists():
        die(f"Không thấy {cfg}. Tạo dự án bằng pipeline/new_project.py trước.")
    return parse_flat_yaml(cfg.read_text(encoding="utf-8"))


# ---------- Tệp và checksum ----------

def sha256_file(path: Path, chunk: int = 8 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def human_size(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1000
    return f"{n:.1f} TB"


def is_junk(path: Path) -> bool:
    return (path.name in JUNK_NAMES or path.name.startswith("._") or ".dang-" in path.name  # file đang ghi dở
            or any(part in JUNK_DIRS for part in path.parts))


def media_files(root: Path, exts=MEDIA_EXT) -> list[Path]:
    """File media cần xử lý (bỏ rác hệ điều hành và proxy/thumbnail do máy quay tự tạo)."""
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in exts and not is_junk(p)
        and not any(part in CAMERA_SIDE_DIRS for part in p.relative_to(root).parts[:-1])
    )


# ---------- Mã clip ----------
# File gốc giữ nguyên tên của máy quay (C0001.MP4 có thể lặp lại giữa các thẻ).
# Mọi thứ sinh ra sau đó (phân tích, lời thoại, gợi ý cảnh) dùng MÃ CLIP duy nhất:
#     D<ngày>_CAM-<máy>_R<roll>_<tên gốc>      ví dụ D1_CAM-A_R02_C0001

def clip_id(rel: Path) -> str:
    """rel: đường dẫn tương đối trong 01_Raw hoặc 09_Proxy."""
    parts = rel.parts
    if len(parts) >= 4 and parts[0].startswith("D") and parts[1].startswith("CAM-") and parts[2].startswith("ROLL-"):
        return f"{parts[0]}_{parts[1]}_R{parts[2][5:]}_{slugify(rel.stem)}"
    return slugify("_".join(list(parts[:-1]) + [rel.stem]))


def find_clip(media: Path, cid: str, prefer_proxy: bool = True) -> Path | None:
    """Tìm file theo mã clip. Ưu tiên proxy (frame rate cố định, có tiếng đã ghép)."""
    roots = ["09_Proxy", "01_Raw"] if prefer_proxy else ["01_Raw"]
    for sub in roots:
        root = media / sub
        if not root.is_dir():
            continue
        for f in media_files(root, VIDEO_EXT):
            if clip_id(f.relative_to(root)) == cid:
                return f
    return None


# ---------- FFmpeg ----------

def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def probe(path: Path) -> dict:
    need("ffprobe")
    out = run(["ffprobe", "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", str(path)]).stdout
    return json.loads(out)


def video_stream(info: dict) -> dict | None:
    return next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)


def has_audio(info: dict) -> bool:
    return any(s.get("codec_type") == "audio" for s in info.get("streams", []))


def duration(info: dict) -> float:
    try:
        return float(info["format"]["duration"])
    except (KeyError, ValueError):
        return 0.0


def _rate(value: str) -> float:
    try:
        num, den = value.split("/")
        return float(num) / float(den) if float(den) else 0.0
    except (ValueError, AttributeError):
        return 0.0


def frame_rate(info: dict) -> tuple[float, bool]:
    """Trả về (fps trung bình, có phải VFR không).

    VFR (frame rate thay đổi) hay gặp ở video điện thoại và quay màn hình: dễ lệch tiếng khi dựng.
    """
    v = video_stream(info) or {}
    avg, nominal = _rate(v.get("avg_frame_rate", "0/0")), _rate(v.get("r_frame_rate", "0/0"))
    vfr = bool(avg and nominal and abs(avg - nominal) / nominal > 0.01)
    return (avg or nominal), vfr
