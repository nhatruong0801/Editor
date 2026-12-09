# Pipeline — phần máy chạy

Python 3.10+ và FFmpeg. Không cần cài thư viện nào khác cho phần lõi.

| Script | Công đoạn | Việc làm |
|---|---|---|
| `new_project.py` | 1. Brief | Tạo thư mục dự án từ `projects/_mau`, tạo sẵn cấu trúc media |
| `ingest.py` | 3. Nhập dữ liệu | Copy **nguyên vẹn** cả thẻ (giữ tên và cấu trúc) vào nhiều ổ, mỗi thẻ một ROLL, đọc thẻ một lần, kiểm tra SHA-256 và dung lượng, ghi `ingest-log.csv`, báo có được format thẻ không |
| `proxy.py` | 4. Proxy | Tạo proxy 1080p ProRes Proxy vào `09_Proxy/`, **giữ tên và timecode** để phần mềm dựng tự nối lại, ép video VFR về frame rate cố định |
| `analyze.py` | 5. Phân tích | Tìm cảnh cắt, đoạn nhiều chuyển động, đoạn âm thanh to, lời nói, beat (theo công thức ngách) → `goi-y-canh.csv` |
| `xuat_loi.py` | 6. Chọn cảnh | Xuất lời thoại thành phụ đề `.srt` và `bien-ban.md` để chọn câu (dùng cho phỏng vấn, vlog) |
| `sync_am_thanh.py` | 4b. Ghép âm thanh | Ghép tiếng micro cài áo / máy ghi âm riêng vào proxy bằng so khớp sóng âm |
| `dung_tho.py` | 7–8. Lắp ghép | Dựng bản thô từ danh sách câu đã chọn: cắt, nối, đổi tỉ lệ khung, phụ đề, chuẩn âm lượng → `03_Review/` |
| `so_lieu.py` | 11. Rút kinh nghiệm | Báo cáo đạt lần đầu, số phiên bản, thời gian, lỗi hay gặp |
| `run.py` | 4 + 5 | Chạy proxy và phân tích một lần |
| `kiem_tra_may.py` | — | Kiểm tra máy đã cài đủ FFmpeg, Whisper, librosa chưa |
| `qc.py` | 9. Kiểm tra | Tên file, thời lượng, tỉ lệ khung, codec, frame rate, bitrate, độ to âm thanh, đỉnh âm, khung đen; ghi `so-lieu-qc.csv` |
| `duyet_mau.py` | 7b. Duyệt mẫu lô | Rút mẫu ngẫu nhiên từ lô 1–100 clip, người duyệt điền đạt/lỗi, kết luận lô được giao hay không theo ngưỡng của công thức (Hiến pháp 4.3) |
| `luu_ho_so.py` | Sao lưu | Chép hồ sơ dự án (brief, log checksum, lời thoại, số liệu) ra ổ Master và Drive, giữ bản cũ. `ingest.py` tự gọi |
| `kiem_tra_kho.py` | Lưu trữ | Đọc lại toàn bộ footage, so với checksum lúc nhập: bắt file hỏng âm thầm, file thiếu. Chạy 6 tháng/lần và sau khi chuyển kho |

## Cài đặt

```bash
# macOS
brew install ffmpeg
# Windows
winget install ffmpeg

# Tùy chọn: chép lời và nhận diện beat
pip install faster-whisper librosa

# Kiểm tra máy đã sẵn sàng chưa (chạy trên mọi máy mới)
python3 pipeline/kiem_tra_may.py --day-du
```

> **Chọn model:** mặc định `small`. Cần chép chính xác hơn thì chạy `WHISPER_MODEL=medium python3 pipeline/run.py ...`
> (chậm hơn khoảng 2–3 lần). Phỏng vấn tiếng Anh: thêm `WHISPER_LANG=en`.
>
> **Lưu ý tốc độ:** chép lời bằng Whisper trên CPU chạy khoảng 0.3–1 lần thời lượng video (model `small`).
> Event 4 ngày có thể có hàng chục giờ footage: chỉ bật `loi_noi` cho ngách thật sự cần (có người nói),
> hoặc chạy qua đêm. Máy có GPU NVIDIA hoặc Mac chip M chạy nhanh hơn nhiều.

## Cấu trúc media chuẩn (trên ổ Master, NAS hoặc Drive)

```
YYYY-MM_Ten-Du-An/
  01_Raw/D1/CAM-A/ROLL-01/...           footage gốc: nguyên cấu trúc thẻ, không bao giờ đổi tên
  02_Assets/                            logo, nhạc, font, đồ họa
  03_Review/                            bản nháp gửi duyệt
  04_Final/                             bản đã duyệt
  09_Proxy/D1/CAM-A/ROLL-01/...         proxy cùng tên, cùng cấu trúc (tạo lại được bất cứ lúc nào)
```

## Một ngày làm việc

```bash
# Sáng: tạo dự án (một lần)
python3 pipeline/new_project.py --ten "Gala Cuối Năm" --ngach event \
    --media /Volumes/MASTER_1 /Volumes/MASTER_2

# Mỗi lần nhận thẻ
python3 pipeline/ingest.py --nguon /Volumes/CARD_A --ngay 1 --may A \
    --dich /Volumes/MASTER_1 /Volumes/MASTER_2 --du-an projects/2026-12_Gala-Cuoi-Nam

# Sau khi nhập: proxy + phân tích + gợi ý cảnh
python3 pipeline/run.py --du-an projects/2026-12_Gala-Cuoi-Nam \
    --media /Volumes/MASTER_1/2026-12_Gala-Cuoi-Nam

# Trước khi giao
python3 pipeline/qc.py --du-an projects/2026-12_Gala-Cuoi-Nam \
    /Volumes/MASTER_1/2026-12_Gala-Cuoi-Nam/03_Review/*.mp4
```

## Luồng phỏng vấn đầy đủ (có micro cài áo)

```bash
D=projects/2026-12_Phong-van-CEO; M=/Volumes/MASTER_1/2026-12_Phong-van-CEO
python3 pipeline/ingest.py --nguon <thư mục video> --ngay 1 --may A     --dich ... --du-an $D
python3 pipeline/ingest.py --nguon <thư mục ghi âm> --ngay 1 --may AUDIO --dich ... --du-an $D
python3 pipeline/proxy.py --media $M
python3 pipeline/sync_am_thanh.py --du-an $D --media $M     # bỏ qua nếu không thu âm riêng
python3 pipeline/run.py --du-an $D --media $M --bo-proxy    # phân tích + chép lời
python3 pipeline/xuat_loi.py --du-an $D                     # → loi-thoai/tat-ca-cau.csv
#   mở tat-ca-cau.csv, điền cột "clip" (1, 2, Hook...) cho câu muốn dùng
python3 pipeline/dung_tho.py --du-an $D --media $M --danh-sach $D/loi-thoai/tat-ca-cau.csv
python3 pipeline/qc.py --du-an $D $M/03_Review/*.mp4
python3 pipeline/so_lieu.py --du-an $D
```

## Giới hạn đã biết

- **Chép lời:** Whisper có thể "bịa lời" trên đoạn nhạc hoặc ồn. Đoạn Whisper tự chấm không chắc chắn bị bỏ, nhưng vẫn phải đọc lại biên bản.
- **Bản thô cắt giữa khung:** chưa nhận diện khuôn mặt. Người được quay đứng lệch thì phải chỉnh khung trong phần mềm dựng.
- **Ghép âm thanh:** cần micro máy quay có thu tiếng (dù nhỏ) để so khớp. Video câm không ghép được.
- **Màu:** proxy và bản thô không chuyển màu Log (S-Log, V-Log...) sang màu chuẩn.
- **Chưa làm:** chạy theo lô với duyệt mẫu tự động, thư mục theo dõi tự chạy.

## Bộ test

```bash
python3 tests/test_pipeline.py     # khoảng 1 phút, không cần mạng hay footage thật
```

**Chạy trước và sau mỗi lần sửa script.** Test hỏng thì không được đưa thay đổi lên `main`.
Thêm tính năng mới thì thêm test cho nó.

## Nguyên tắc khi sửa pipeline

- Script mô tả **công đoạn**. Đổi công cụ bên trong (ví dụ đổi Whisper sang công cụ khác) không được đổi đầu vào/đầu ra.
- Mọi script phải **chạy lại được an toàn**: việc đã xong thì bỏ qua, không ghi đè footage gốc.
- Không đổi tên file gốc. Clip được gọi bằng mã clip `D1_CAM-A_R01_C0001` (xem `playbook/dat-ten.md`).
- Mỗi dự án giữ bản sao công thức (`cong-thuc.yaml`). Sửa `recipes/` chỉ ảnh hưởng dự án tạo sau đó.
- Đầu ra là định dạng mở: CSV, JSON, Markdown.
