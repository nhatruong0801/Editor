#!/usr/bin/env python3
"""Bộ test tự động cho toàn bộ dây chuyền hậu kỳ.

Chạy TRƯỚC và SAU mỗi lần sửa script trong pipeline/:
    python3 tests/test_pipeline.py

Test tự tạo footage giả lập bằng FFmpeg trong thư mục tạm, không cần mạng, không cần footage thật,
không tải model Whisper (dùng model giả). Một test hỏng nghĩa là có thay đổi làm vỡ một công đoạn.
"""
from __future__ import annotations

import csv
import importlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "pipeline"))

HAS_FFMPEG = bool(shutil.which("ffmpeg"))
HAS_NUMPY = importlib.util.find_spec("numpy") is not None


def ff(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def run_main(module: str, *argv: str) -> tuple[int, str]:
    """Chạy main() của một script trong pipeline/, trả về (mã thoát, toàn bộ output)."""
    mod = importlib.import_module(module)
    out = io.StringIO()
    old = sys.argv
    sys.argv = [module, *map(str, argv)]
    code = 0
    try:
        with redirect_stdout(out), redirect_stderr(out):
            mod.main()
    except SystemExit as e:
        code = e.code or 0
    finally:
        sys.argv = old
    return code, out.getvalue()


def fake_whisper(segments: list[dict]) -> None:
    """Thay faster-whisper bằng model giả trả về các đoạn cho trước."""
    seg_objs = [types.SimpleNamespace(**s) for s in segments]

    class Model:
        def __init__(self, *a, **k):
            pass

        def transcribe(self, *a, **k):
            return iter(seg_objs), None

    sys.modules["faster_whisper"] = types.SimpleNamespace(WhisperModel=Model)
    import analyze
    analyze._MODELS.clear()


def make_sony_card(root: Path, freq: int, seconds: int = 3) -> None:
    d = root / "PRIVATE" / "M4ROOT"
    for sub in ("CLIP", "SUB", "THMBNL"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    ff("-f", "lavfi", "-i", f"testsrc2=s=320x180:d={seconds}:r=25", "-f", "lavfi", "-i", f"sine=f={freq}:d={seconds}",
       "-c:v", "libx264", "-c:a", "aac", str(d / "CLIP" / "C0001.MP4"))
    (d / "CLIP" / "C0001M01.XML").write_text(f"<xml>{freq}</xml>")
    shutil.copy(d / "CLIP" / "C0001.MP4", d / "SUB" / "C0001S03.MP4")
    (d / "THMBNL" / "C0001T01.JPG").write_text("jpg")
    (root / ".DS_Store").write_text("rác")


@unittest.skipUnless(HAS_FFMPEG, "cần FFmpeg")
class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="editor-test-"))
        self.m1, self.m2 = self.tmp / "M1", self.tmp / "M2"
        self.m1.mkdir()
        self.m2.mkdir()
        code, out = run_main("new_project", "--ten", "Test Du An", "--ngach", "phong-van", "--thang", "2026-01",
                             "--media", self.m1, self.m2, "--thu-muc", self.tmp / "projects")
        self.assertEqual(code, 0, out)
        self.proj = self.tmp / "projects" / "2026-01_Test-Du-An"
        self.media = self.m1 / "2026-01_Test-Du-An"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ingest(self, src: Path, day: int = 1, cam: str = "A") -> tuple[int, str]:
        return run_main("ingest", "--nguon", src, "--ngay", day, "--may", cam,
                        "--dich", self.m1, self.m2, "--du-an", self.proj)

    def log_rows(self) -> list[dict]:
        with (self.proj / "ingest-log.csv").open(encoding="utf-8") as fh:
            return list(csv.DictReader(fh))

    # ---------- Tạo dự án ----------

    def test_tao_du_an_giu_ban_sao_cong_thuc(self):
        self.assertTrue((self.proj / "cong-thuc.yaml").exists())
        self.assertIn("phong-van", (self.proj / "brief.md").read_text(encoding="utf-8"))
        for d in ("01_Raw", "02_Assets", "03_Review", "04_Final", "09_Proxy"):
            self.assertTrue((self.media / d).is_dir(), d)

    # ---------- Nhập dữ liệu ----------

    def test_nhap_the_giu_nguyen_cau_truc_va_chia_roll(self):
        make_sony_card(self.tmp / "THE1", 300)
        make_sony_card(self.tmp / "THE2", 500)  # bộ đếm reset: cũng tên C0001
        code, out = self.ingest(self.tmp / "THE1")
        self.assertEqual(code, 0, out)
        self.assertIn("🟢", out)
        code, out = self.ingest(self.tmp / "THE2")
        self.assertEqual(code, 0, out)
        for root in (self.m1, self.m2):
            base = root / "2026-01_Test-Du-An" / "01_Raw" / "D1" / "CAM-A"
            for roll in ("ROLL-01", "ROLL-02"):
                for f in ("CLIP/C0001.MP4", "CLIP/C0001M01.XML", "SUB/C0001S03.MP4", "THMBNL/C0001T01.JPG"):
                    self.assertTrue((base / roll / "PRIVATE" / "M4ROOT" / f).exists(), f"{root.name}/{roll}/{f}")
            self.assertFalse(list(base.rglob(".DS_Store")), "không được copy rác hệ điều hành")

    def test_nhap_lai_khong_copy_trung(self):
        make_sony_card(self.tmp / "THE1", 300)
        self.ingest(self.tmp / "THE1")
        before = len([r for r in self.log_rows() if r["ket_qua"] == "OK"])
        code, out = self.ingest(self.tmp / "THE1")
        self.assertEqual(code, 0, out)
        self.assertIn("ROLL-01", out)
        self.assertEqual(before, len([r for r in self.log_rows() if r["ket_qua"] == "OK"]))
        self.assertFalse((self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-02").exists())

    def test_copy_hong_thi_chan_format_va_chay_lai_tu_sua(self):
        make_sony_card(self.tmp / "THE1", 300)
        import ingest
        real = ingest.copy_tee

        def broken(src, dests):
            h = real(src, dests)
            for d in dests:
                if "/M2/" in d.as_posix() and d.suffix == ".MP4":
                    with d.open("r+b") as f:
                        f.seek(64)
                        f.write(b"Z")
            return h

        ingest.copy_tee = broken
        try:
            code, out = self.ingest(self.tmp / "THE1")
        finally:
            ingest.copy_tee = real
        self.assertEqual(code, 2, out)
        self.assertIn("KHÔNG FORMAT THẺ", out)
        code, out = self.ingest(self.tmp / "THE1")
        self.assertEqual(code, 0, out)
        self.assertIn("🟢", out)

    def test_o_het_cho_thi_khong_copy_gi(self):
        make_sony_card(self.tmp / "THE1", 300)
        import collections
        usage = collections.namedtuple("usage", "total used free")
        real = shutil.disk_usage
        shutil.disk_usage = lambda p: usage(10**9, 10**9, 10)
        try:
            code, out = self.ingest(self.tmp / "THE1")
        finally:
            shutil.disk_usage = real
        self.assertNotEqual(code, 0)
        self.assertIn("không đủ chỗ", out)
        self.assertFalse((self.media / "01_Raw" / "D1").exists())

    # ---------- Proxy ----------

    def test_proxy_giu_ten_timecode_va_sua_vfr(self):
        raw = self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-01" / "CLIP"
        raw.mkdir(parents=True)
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:d=2:r=25", "-c:v", "libx264", "-timecode", "01:00:00:00",
           str(raw / "C0001.MOV"))
        phone = self.media / "01_Raw" / "D1" / "CAM-PHONE" / "ROLL-01"
        phone.mkdir(parents=True)
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:d=3:r=30", "-vf",
           "setpts='if(lt(N,45),N/30/TB,(N*1.5)/30/TB)'", "-fps_mode", "vfr", "-c:v", "libx264",
           str(phone / "IMG_0001.MP4"))
        sub = self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-01" / "SUB"
        sub.mkdir(parents=True)
        shutil.copy(raw / "C0001.MOV", sub / "C0001S03.MOV")

        code, out = run_main("proxy", "--media", self.media)
        self.assertEqual(code, 0, out)
        self.assertIn("VFR", out)
        from common import frame_rate, probe
        from proxy import source_timecode
        p = self.media / "09_Proxy" / "D1" / "CAM-A" / "ROLL-01" / "CLIP" / "C0001.mov"
        self.assertTrue(p.exists(), "proxy phải giữ tên gốc để phần mềm dựng tự nối lại")
        self.assertEqual(source_timecode(probe(p)), "01:00:00:00")
        _, vfr = frame_rate(probe(self.media / "09_Proxy" / "D1" / "CAM-PHONE" / "ROLL-01" / "IMG_0001.mov"))
        self.assertFalse(vfr)
        self.assertFalse((self.media / "09_Proxy" / "D1" / "CAM-A" / "ROLL-01" / "SUB").exists(),
                         "không tạo proxy cho proxy do máy quay tự sinh")

    # ---------- Ghép âm thanh ----------

    @unittest.skipUnless(HAS_NUMPY, "cần numpy")
    def test_ghep_am_thanh_dung_do_lech(self):
        aud = self.media / "01_Raw" / "D1" / "CAM-AUDIO" / "ROLL-01"
        aud.mkdir(parents=True)
        lav = aud / "LAV01.wav"
        # tín hiệu có nhịp không đều để so khớp duy nhất
        ff("-f", "lavfi", "-i",
           "aevalsrc='0.8*sin(2*PI*120*t)*gt(sin(2*PI*0.37*t)+sin(2*PI*1.13*t)+sin(2*PI*2.71*t),0.6)':s=48000:d=25",
           str(lav))
        cam = self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-01"
        cam.mkdir(parents=True)
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:d=10:r=25", "-ss", "4.2", "-t", "10", "-i", str(lav),
           "-f", "lavfi", "-i", "anoisesrc=a=0.02:d=10",
           "-filter_complex", "[1]lowpass=f=2000,volume=0.3[c];[c][2]amix=inputs=2:duration=first[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac", str(cam / "C0001.MP4"))
        ff("-f", "lavfi", "-i", "testsrc2=s=320x180:d=6:r=25", "-f", "lavfi", "-i", "sine=f=200:d=6",
           "-c:v", "libx264", "-c:a", "aac", str(cam / "C0002.MP4"))
        run_main("proxy", "--media", self.media)
        code, out = run_main("sync_am_thanh", "--du-an", self.proj, "--media", self.media)
        self.assertEqual(code, 0, out)
        with (self.proj / "sync-am-thanh.csv").open(encoding="utf-8") as fh:
            rows = {r["video"]: r for r in csv.DictReader(fh)}
        self.assertEqual(rows["D1_CAM-A_R01_C0001"]["ket_qua"], "DA_GHEP", out)
        self.assertAlmostEqual(float(rows["D1_CAM-A_R01_C0001"]["do_lech_giay"]), 4.2, delta=0.05)
        self.assertEqual(rows["D1_CAM-A_R01_C0002"]["ket_qua"], "KHONG_KHOP", out)

    # ---------- Phân tích, chép lời, dựng bản thô, kiểm tra ----------

    def _footage_co_loi(self) -> None:
        cam = self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-01"
        cam.mkdir(parents=True)
        ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:d=12:r=25", "-f", "lavfi", "-i", "sine=f=220:d=12",
           "-c:v", "libx264", "-c:a", "aac", str(cam / "C0001.MP4"))

    def test_chep_loi_loc_doan_bia_va_ma_clip(self):
        self._footage_co_loi()
        fake_whisper([
            {"start": 0.0, "end": 3.0, "text": "Câu thật.", "no_speech_prob": 0.1, "avg_logprob": -0.3},
            {"start": 3.0, "end": 6.0, "text": "Câu bịa.", "no_speech_prob": 0.9, "avg_logprob": -2.0},
        ])
        code, out = run_main("run", "--du-an", self.proj, "--media", self.media)
        self.assertEqual(code, 0, out)
        data = json.loads((self.proj / "analysis" / "D1_CAM-A_R01_C0001.json").read_text(encoding="utf-8"))
        self.assertEqual([s["text"] for s in data["loi_noi"]], ["Câu thật."])

        # sửa công thức (đổi tín hiệu) → phải phân tích lại
        snap = self.proj / "cong-thuc.yaml"
        snap.write_text(snap.read_text(encoding="utf-8").replace("[loi_noi, canh_cat]", "[canh_cat]"),
                        encoding="utf-8")
        code, out = run_main("analyze", "--du-an", self.proj, "--media", self.media)
        self.assertIn("Phân tích", out)
        data = json.loads((self.proj / "analysis" / "D1_CAM-A_R01_C0001.json").read_text(encoding="utf-8"))
        self.assertNotIn("loi_noi", data)

    def test_dung_tho_qua_kiem_tra_va_ghi_so_lieu(self):
        self._footage_co_loi()
        fake_whisper([
            {"start": 0.5, "end": 4.0, "text": "Doanh thu tăng gấp đôi.", "no_speech_prob": 0.1, "avg_logprob": -0.2},
            {"start": 5.0, "end": 9.0, "text": "Nhờ hệ thống vận hành tốt.", "no_speech_prob": 0.1, "avg_logprob": -0.2},
        ])
        run_main("run", "--du-an", self.proj, "--media", self.media)
        code, out = run_main("xuat_loi", "--du-an", self.proj)
        self.assertEqual(code, 0, out)
        sel = self.proj / "loi-thoai" / "tat-ca-cau.csv"
        with sel.open(encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 2)
        for r in rows:
            r["clip"] = "1"
        with sel.open("w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
        # công thức của dự án này cho phép clip ngắn
        snap = self.proj / "cong-thuc.yaml"
        snap.write_text(snap.read_text(encoding="utf-8").replace("[20, 90]", "[3, 90]"), encoding="utf-8")

        code, out = run_main("dung_tho", "--du-an", self.proj, "--media", self.media, "--danh-sach", sel)
        self.assertEqual(code, 0, out)
        clip = self.media / "03_Review" / "Test-Du-An_Clip-1_9x16_v01.mp4"
        self.assertTrue(clip.exists(), out)
        from common import probe, video_stream
        v = video_stream(probe(clip))
        self.assertEqual((v["width"], v["height"]), (1080, 1920))

        code, out = run_main("qc", "--du-an", self.proj, clip)
        self.assertEqual(code, 0, f"bản thô phải qua kiểm tra kỹ thuật:\n{out}")
        code, out = run_main("so_lieu", "--du-an", self.proj)
        self.assertIn("100%", out)

        code, out = run_main("dung_tho", "--du-an", self.proj, "--media", self.media, "--danh-sach", sel)
        self.assertTrue((self.media / "03_Review" / "Test-Du-An_Clip-1_9x16_v02.mp4").exists(),
                        "dựng lại phải ra phiên bản mới, không ghi đè")

    def test_qc_bat_loi(self):
        bad = self.tmp / "final real.mp4"
        ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:d=4:r=30", "-f", "lavfi", "-i", "color=black:s=1920x1080:d=2:r=30",
           "-f", "lavfi", "-i", "testsrc2=s=1920x1080:d=4:r=30", "-f", "lavfi", "-i", "sine=f=300:d=10",
           "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0[v];[3]volume=8[a]", "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-c:a", "aac", str(bad))
        code, out = run_main("qc", "--du-an", self.proj, bad)
        self.assertEqual(code, 1)
        for loi in ("Tên file", "Khung đen", "Độ to"):
            self.assertRegex(out, f"❌ {loi}")


    # ---------- Hồ sơ dự án, kho lưu trữ, duyệt mẫu ----------

    def test_nhap_the_tu_sao_luu_ho_so_ra_o_dich(self):
        card = self.tmp / "CARD"
        make_sony_card(card, 440)
        self.ingest(card)
        for m in (self.m1, self.m2):
            log = m / "2026-01_Test-Du-An" / "Ho-So" / "ingest-log.csv"
            self.assertTrue(log.exists(), f"log checksum phải có bản ở {m}")
            self.assertEqual(log.read_bytes(), (self.proj / "ingest-log.csv").read_bytes())

    def test_luu_ho_so_giu_ban_cu_khong_ghi_de(self):
        brief = self.proj / "brief.md"
        brief.write_text("bản 1", encoding="utf-8")
        code, out = run_main("luu_ho_so", "--du-an", self.proj, "--dich", self.m1)
        self.assertEqual(code, 0, out)
        brief.write_text("bản 2", encoding="utf-8")
        code, out = run_main("luu_ho_so", "--du-an", self.proj, "--dich", self.m1)
        self.assertEqual(code, 0, out)
        ho_so = self.media / "Ho-So"
        self.assertEqual((ho_so / "brief.md").read_text(encoding="utf-8"), "bản 2")
        cu = list((ho_so / "_ban-cu").rglob("brief.md"))
        self.assertEqual([c.read_text(encoding="utf-8") for c in cu], ["bản 1"], "bản cũ phải được giữ lại")
        code, out = run_main("luu_ho_so", "--du-an", self.proj, "--dich", self.m1)
        self.assertIn("0 file mới/đổi", out)

    def test_kiem_tra_kho_bat_file_hong_va_thieu(self):
        card = self.tmp / "CARD"
        make_sony_card(card, 440)
        self.ingest(card)
        code, out = run_main("kiem_tra_kho", "--du-an", self.proj, "--o", self.m1, self.m2)
        self.assertEqual(code, 0, out)
        roll = self.media / "01_Raw" / "D1" / "CAM-A" / "ROLL-01"
        clip = roll / "PRIVATE" / "M4ROOT" / "CLIP" / "C0001.MP4"
        data = bytearray(clip.read_bytes())
        data[len(data) // 2] ^= 0xFF  # bit rot: cùng dung lượng, khác nội dung
        clip.write_bytes(bytes(data))
        (roll / "PRIVATE" / "M4ROOT" / "CLIP" / "C0001M01.XML").unlink()
        code, out = run_main("kiem_tra_kho", "--du-an", self.proj, "--o", self.m1)
        self.assertEqual(code, 2, out)
        self.assertIn("SAI CHECKSUM: D1/CAM-A/ROLL-01/PRIVATE/M4ROOT/CLIP/C0001.MP4", out)
        self.assertIn("THIẾU: D1/CAM-A/ROLL-01/PRIVATE/M4ROOT/CLIP/C0001M01.XML", out)
        code, out = run_main("kiem_tra_kho", "--du-an", self.proj, "--o", self.m2)
        self.assertEqual(code, 0, "ổ còn lại vẫn nguyên vẹn")

    def _lo_gia(self, n: int, qc_dat: bool = True) -> list[Path]:
        review = self.media / "03_Review"
        files = []
        with (self.proj / "so-lieu-qc.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["thoi_gian", "file", "dat", "so_loi", "loi"])
            for i in range(1, n + 1):
                f = review / f"Test-Du-An_Clip-{i}_9x16_v01.mp4"
                f.write_bytes(b"x")
                files.append(f)
                w.writerow(["2026-01-01T00:00:00", f.name, int(qc_dat), 0, ""])
        return files

    def _duyet(self, lo: str, so_loi: int) -> None:
        path = self.proj / "duyet-mau" / f"{lo}.csv"
        lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
        head, body = lines[0], lines[1:]
        rows = list(csv.DictReader(body))
        loi = so_loi
        for r in rows:
            if r["trong_mau"] == "1":
                r["ket_qua"] = "loi" if loi > 0 else "dat"
                loi -= 1
        with path.open("w", newline="", encoding="utf-8-sig") as fh:
            fh.write(head)
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    def test_duyet_mau_lo_100_clip(self):
        files = self._lo_gia(100)
        code, out = run_main("duyet_mau", "rut", "--du-an", self.proj, "--lo", "lo1", "--seed", "7", *files)
        self.assertEqual(code, 0, out)
        text = (self.proj / "duyet-mau" / "lo1.csv").read_text(encoding="utf-8-sig").splitlines()
        rows = list(csv.DictReader(ln for ln in text if not ln.startswith("#")))
        self.assertEqual(sum(r["trong_mau"] == "1" for r in rows), 10, "100 clip × 10% = 10 clip mẫu")
        code, out = run_main("duyet_mau", "rut", "--du-an", self.proj, "--lo", "lo1", *files)
        self.assertNotEqual(code, 0, "không được rút lại để chọn mẫu khác")

        code, out = run_main("duyet_mau", "ket-luan", "--du-an", self.proj, "--lo", "lo1")
        self.assertEqual(code, 1, "chưa duyệt thì chưa được giao")
        self._duyet("lo1", so_loi=1)
        code, out = run_main("duyet_mau", "ket-luan", "--du-an", self.proj, "--lo", "lo1")
        self.assertEqual(code, 0, f"1/10 lỗi = 10% = ngưỡng thì được giao:\n{out}")
        self._duyet("lo1", so_loi=2)
        code, out = run_main("duyet_mau", "ket-luan", "--du-an", self.proj, "--lo", "lo1")
        self.assertEqual(code, 1, "2/10 lỗi vượt ngưỡng thì không được giao")

    def test_duyet_mau_chan_lo_chua_qua_qc(self):
        files = self._lo_gia(5, qc_dat=False)
        run_main("duyet_mau", "rut", "--du-an", self.proj, "--lo", "lo2", *files)
        self._duyet("lo2", so_loi=0)
        code, out = run_main("duyet_mau", "ket-luan", "--du-an", self.proj, "--lo", "lo2")
        self.assertEqual(code, 1, out)
        self.assertIn("chưa ĐẠT kiểm tra kỹ thuật", out)


class RecipeTest(unittest.TestCase):
    def test_moi_cong_thuc_doc_duoc_va_du_khoa_may(self):
        from common import RECIPES, parse_flat_yaml
        known = {"canh_cat", "chuyen_dong", "do_on", "loi_noi", "beat"}
        for f in sorted(RECIPES.glob("*.yaml")):
            r = parse_flat_yaml(f.read_text(encoding="utf-8"))
            with self.subTest(cong_thuc=f.name):
                for key in ("ngach", "tin_hieu", "dinh_dang_xuat", "thoi_luong_giay", "loudness_lufs"):
                    self.assertIn(key, r)
                self.assertTrue(set(r["tin_hieu"]) <= known, r["tin_hieu"])
                lo, hi = r["thoi_luong_giay"]
                self.assertLess(lo, hi)
                for fmt in r["dinh_dang_xuat"]:
                    self.assertRegex(str(fmt), r"^\d+x\d+$")

    def test_ma_clip(self):
        from common import clip_id
        self.assertEqual(clip_id(Path("D2/CAM-B/ROLL-03/PRIVATE/M4ROOT/CLIP/C0001.MP4")), "D2_CAM-B_R03_C0001")
        self.assertEqual(clip_id(Path("D1/CAM-A/ROLL-01/Phỏng vấn (1).mov")), "D1_CAM-A_R01_Phong-van-1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
