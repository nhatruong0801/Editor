# Pipeline — phần máy chạy

Python 3.10+ và FFmpeg. Không cần cài thư viện nào khác cho phần lõi.

| Script | Công đoạn | Việc làm |
|---|---|---|
| `new_project.py` | 1. Brief | Tạo thư mục dự án từ `projects/_mau`, tạo sẵn cấu trúc media |
| `ingest.py` | 3. Nhập dữ liệu | Copy vào nhiều ổ, kiểm tra SHA-256, đổi tên chuẩn, ghi `ingest-log.csv`, báo có được format thẻ không |
| `proxy.py` | 4. Proxy | Tạo proxy 1080p ProRes Proxy vào `09_Proxy/` |
| `analyze.py` | 5. Phân tích | Tìm cảnh cắt, đoạn nhiều chuyển động, đoạn âm thanh to, lời nói, beat (theo công thức ngách) → `goi-y-canh.csv` |
| `xuat_loi.py` | 6. Chọn cảnh | Xuất lời thoại thành phụ đề `.srt` và `bien-ban.md` để chọn câu (dùng cho phỏng vấn, vlog) |
| `run.py` | 4 + 5 | Chạy proxy và phân tích một lần |
| `kiem_tra_may.py` | — | Kiểm tra máy đã cài đủ FFmpeg, Whisper, librosa chưa |
| `qc.py` | 9. Kiểm tra | Tên file, thời lượng, tỉ lệ khung, độ to âm thanh, đỉnh âm, khung đen |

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
  01_Raw/D1/CAM-A/D1_CAM-A_C0001.MP4    footage gốc, không bao giờ sửa
  02_Assets/                            logo, nhạc, font, đồ họa
  03_Review/                            bản nháp gửi duyệt
  04_Final/                             bản đã duyệt
  09_Proxy/                             proxy (tạo lại được bất cứ lúc nào)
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

## Chưa làm (giai đoạn 3–4)

- **Tự lắp bản dựng thô** từ `goi-y-canh.csv` theo `cau_truc` của công thức (xuất EDL/OTIO để mở trong Premiere/Resolve).
- **Chạy theo lô** 1–100 clip với chế độ duyệt mẫu.
- **Thư mục theo dõi**: thả footage vào là máy tự chạy.

## Nguyên tắc khi sửa pipeline

- Script mô tả **công đoạn**. Đổi công cụ bên trong (ví dụ đổi Whisper sang công cụ khác) không được đổi đầu vào/đầu ra.
- Mọi script phải **chạy lại được an toàn**: việc đã xong thì bỏ qua, không ghi đè footage gốc.
- Đầu ra là định dạng mở: CSV, JSON, Markdown.
