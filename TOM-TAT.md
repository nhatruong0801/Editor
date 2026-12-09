# Tóm tắt hệ thống hậu kỳ — trạng thái ngày 2026-12-09

> Đọc file này đầu tiên khi mở hội thoại mới. Nó cho biết hệ thống có gì, đã làm đến đâu, còn thiếu gì.

## 1. Mục tiêu

Hệ thống làm video **tự vận hành không cần người sáng lập**, dùng cho mọi ngách
(phỏng vấn, event, recap, highlight, vlog, công nghệ, lifestyle, võ thuật, nhạc).
Ra 1 clip hay 100 clip đều cùng một quy trình, và sống được lâu dài nhờ luật viết ra, định dạng mở, có test và sổ cải tiến.

Bài toán thật: team 4 người, footage 4K, khoảng 2TB, event 4 ngày với 100 người. Hiện đang có sẵn footage phỏng vấn để chạy thử.

## 2. Chia việc giữa 4 nơi

| Nơi | Giữ gì |
|---|---|
| **Laptop** | Nhập thẻ, proxy, dựng, render 4K. Chỉ là chỗ làm việc, không giữ bản duy nhất |
| **Ổ Master 1 + 2 (+ bản thứ 3 ở nơi khác)** | Footage gốc (3-2-1) và bản sao hồ sơ dự án (`Ho-So/`) |
| **GitHub (repo Editor)** | Chỉ giữ **luật**: hiến pháp, playbook, công thức, script, test. **Không** chứa media hay hồ sơ khách |
| **Google Drive** | Thư mục **Editor - He thong hau ky**: bản review, bản giao, hồ sơ dự án |
| **Cloud (Claude)** | Chép lời, chọn câu, kiểm tra, cải tiến công thức. Ổ chỉ khoảng 59GB, không chứa footage |

## 3. Bản đồ repo

```
hien-phap.md          Tầng 1: luật bất biến (v1.0, CHƯA PHÊ CHUẨN)
playbook/             Tầng 2: quy trình chuẩn, checklist, vai trò, kế nhiệm, người mới
recipes/*.yaml        Tầng 2: công thức từng ngách. Mở ngách mới = thêm 1 file
pipeline/*.py         Tầng 3: script Python + FFmpeg
tests/                17 test tự động
.claude/skills/dung-clip/   Lệnh /dung-clip
TOM-TAT.md            File này
```

## 4. Toàn bộ lệnh

Chạy trong thư mục repo trên laptop (`cd ~/Documents/Editor`). Lần đầu cần chuẩn bị:

```bash
git clone https://github.com/nhatruong0801/Editor.git ~/Documents/Editor   # chỉ lần đầu
cd ~/Documents/Editor && git checkout main && git pull
pip install -r requirements.txt                      # Whisper, librosa, numpy (tùy chọn)
python3 pipeline/kiem_tra_may.py --day-du            # máy đủ công cụ chưa → phải 🟢
python3 tests/test_pipeline.py                       # hệ thống còn chạy đúng không → OK
```

### Cách nhanh nhất: để Claude dẫn đi từng bước

```bash
claude        # mở Claude Code trong thư mục repo
```
rồi gõ, ví dụ:
> `/dung-clip` Mục tiêu: 3 clip phỏng vấn CEO đăng TikTok. Đầu vào: ~/Desktop/Footage-PV, quay Sony, micro cài áo. Đầu ra: 9x16, 45–60 giây, có phụ đề. Hạn: thứ Sáu. Không được: dùng nhạc không bản quyền.

### Hoặc tự chạy từng lệnh

| # | Việc | Lệnh |
|---|---|---|
| 1 | Tạo dự án | `python3 pipeline/new_project.py --ten "Phong van CEO" --ngach phong-van --media /Volumes/MASTER_1 /Volumes/MASTER_2` |
| 2 | Nhập thẻ hoặc thư mục footage (checksum, tự sao lưu hồ sơ) | `python3 pipeline/ingest.py --nguon <thẻ hoặc thư mục> --ngay 1 --may A --dich /Volumes/MASTER_1 /Volumes/MASTER_2 --du-an projects/<du-an>` → **chỉ format thẻ khi thấy 🟢** |
| 3 | Proxy + phân tích + chép lời | `python3 pipeline/run.py --du-an projects/<du-an> --media /Volumes/MASTER_1/<du-an>` |
| 3b | Ghép âm thanh thu riêng (nếu có) | `python3 pipeline/sync_am_thanh.py --du-an projects/<du-an> --media /Volumes/MASTER_1/<du-an>` |
| 4 | Xuất lời thoại: phụ đề `.srt`, biên bản, bảng câu | `python3 pipeline/xuat_loi.py --du-an projects/<du-an>` |
| 5 | Chọn câu: điền cột `clip` trong `loi-thoai/tat-ca-cau.csv` | (người duyệt) |
| 6 | Dựng bản thô | `python3 pipeline/dung_tho.py --du-an projects/<du-an> --media /Volumes/MASTER_1/<du-an> --danh-sach projects/<du-an>/loi-thoai/tat-ca-cau.csv` |
| 7 | Kiểm tra kỹ thuật | `python3 pipeline/qc.py --du-an projects/<du-an> /Volumes/MASTER_1/<du-an>/03_Review/*.mp4` |
| 7b | Lô từ 11 clip: rút mẫu → duyệt → kết luận | `python3 pipeline/duyet_mau.py rut --du-an projects/<du-an> --lo lo1 <các file>` rồi `python3 pipeline/duyet_mau.py ket-luan --du-an projects/<du-an> --lo lo1` |
| 8 | Cuối ngày: sao lưu hồ sơ | `python3 pipeline/luu_ho_so.py --du-an projects/<du-an> --dich /Volumes/MASTER_1 /Volumes/MASTER_2` |
| 9 | Xem số liệu | `python3 pipeline/so_lieu.py` |
| 10 | Mỗi 6 tháng, hoặc sau khi chuyển kho: kiểm tra ổ | `python3 pipeline/kiem_tra_kho.py --du-an projects/<du-an> --o /Volumes/<ổ>` |

Thay `<du-an>` bằng tên mà bước 1 in ra (ví dụ `2026-12_Phong-van-CEO`). Xem tên ổ bằng `ls /Volumes`.
Windows: dùng `python` thay `python3`, ổ là `E:\`, gõ cả lệnh trên một dòng.

## 5. Luật quan trọng nhất

- **Không format thẻ** khi chưa có 🟢 (2 bản, checksum khớp).
- **Không đổi tên file gốc** của máy quay. Clip được gọi bằng mã `D1_CAM-A_R01_C0001`.
- **Không đưa media hay hồ sơ dự án lên GitHub.**
- Sửa script → chạy `python3 tests/test_pipeline.py` trước và sau. Test hỏng thì không commit.
- Lỗi được sửa vào **công thức hoặc checklist**, rồi ghi vào `playbook/nhat-ky-cai-tien.md`.

## 6. Đã làm và đã kiểm chứng

- Ba tầng hiến pháp, playbook, công thức cho 9 ngách, 15 script, lệnh `/dung-clip`.
- Nhập thẻ chuẩn DIT: giữ nguyên thẻ, chia ROLL, đọc thẻ một lần, kiểm tra dung lượng, copy lại file hỏng, tự sao lưu hồ sơ.
- Proxy giữ tên và timecode, ép VFR về frame rate cố định. Ghép âm thanh tự động (lệch 4,2 giây được bắt đúng).
- Chép lời có bộ lọc chống bịa lời. Bản thô 9x16 có phụ đề, âm lượng -14 LUFS. Kiểm tra kỹ thuật 9 tiêu chí.
- Duyệt mẫu theo lô (Hiến pháp 4.3), kiểm tra toàn vẹn kho, ghi số liệu vận hành.
- **17 test đều đạt.** Cố tình gài lỗi vào script thì test đều bắt được.
- Drive: thư mục **Editor - He thong hau ky** có cấu trúc mẫu dự án.
- Cloud: môi trường `editor` tự cài Whisper và librosa (chưa kiểm chứng ở phiên mới).

## 7. Chưa kiểm chứng

- **Chưa chạy với footage thật.** Mọi bài test dùng video giả lập, nên độ chính xác chép lời tiếng Việt và tốc độ 4K còn chưa biết.
- GitHub Actions đã chạy bộ test trên máy của GitHub: **đạt** (commit a391daa).

## 8. Việc chỉ người sáng lập làm được

| # | Việc | Cách làm |
|---|---|---|
| 1 | **Repo → Private** (hiện đang Public) | Điện thoại: Safari → `github.com/nhatruong0801/Editor/settings` → aA → Yêu cầu trang web cho máy tính → cuối trang, Danger Zone → Change visibility → Private |
| 2 | **Nhánh mặc định → `main`** (hiện là `claude/nifty-hopper-2mypxb`) | Cùng trang, mục Default branch → ⇄ → main → Update |
| 3 | Chạy footage phỏng vấn thật | Laptop: `git pull` → `claude` → `/dung-clip` |
| 4 | Phê chuẩn Hiến pháp | Đọc `hien-phap.md`, điền bảng Phê chuẩn ở cuối |
| 5 | Chọn người cho từng vai trò, bắt đầu từ DIT | Bài thử trong `playbook/ke-nhiem.md`; lộ trình trong `playbook/nguoi-moi.md` |
| 6 | (Tùy chọn) Cho Claude cloud dùng laptop | App Claude trên Mac → Settings → Claude Code → Remote Control |

GitHub chặn phiên cloud đổi cài đặt repo, nên việc 1 và 2 phải do bạn tự bấm.

## 9. Điểm mù còn lại cho vòng sau

1. Bản thô cắt khung ở giữa, chưa nhận diện khuôn mặt.
2. Chưa có bước chuyển màu Log (S-Log, V-Log) sang màu chuẩn, ví dụ áp LUT theo công thức.
3. 4 người cùng sửa một dự án chưa có cơ chế khóa: có thể ghi đè danh sách dựng của nhau.
4. Chưa có phần đẩy âm thanh lên cloud để chép lời trong khi laptop vẫn dựng tiếp.
5. Chưa có số liệu thật về thời gian làm một clip và số lần phải sửa.

## 10. Câu để dán vào hội thoại mới

> Đọc `TOM-TAT.md` trong repo nhatruong0801/Editor (nhánh `main`). Đây là hệ thống hậu kỳ mình đang xây. Tiếp tục từ mục 9, hoặc giúp mình chạy `/dung-clip` với footage phỏng vấn thật.
