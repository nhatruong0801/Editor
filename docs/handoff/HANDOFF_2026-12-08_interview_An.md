# HANDOFF: buổi 08.12, chuyển từ phiên cloud sang Mac (09/12/2026)

## Đã xong (trên cloud)
- **Preview interview An**: `2026-12-08_NoGi_Funda_Interview_An_preview.mp4`, 9:16, 43.5s, −13.9 LUFS. User đã nhận file trong chat, chưa đăng.
- Nhân vật: **An, đến từ Hà Nội, nói tiếng Việt** (tự giới thiệu ở 45.8s của 6M0A4528.MOV).
- Cấu trúc (theo yêu cầu user): hook 3s → intro → Q&A → clip lẻ + lên nhạc → end ảnh tập thể.
  - Hook: 35.15–38.10 "mình thấy môi trường ở đây chuyên nghiệp, mọi người hòa đồng", nhãn "Vì sao An ở lại?"
  - Q1 "Lần đầu đến phòng tập?": 11.70–25.95 (có cắt bỏ khoảng lặng)
  - Q2 "Điều gì giữ An ở lại?": 30.45–40.75
  - Clip lẻ: 4471, 4416, 4444, 4473, 4417, 4486, 4470, 4467 (mỗi clip ~2s)
  - End: **6M0A4527.JPG** (ảnh tập thể chụp dọc)
- Script dựng lại được: `work/2026-12-08_nogi_funda/build.py`. Transcript Whisper: `iv.json`. Danh sách file Drive: `files.tsv`.
  Chạy lại: tải footage vào `work/2026-12-08_nogi_funda/src/`, rồi `python3 build.py` (cần ffmpeg, Pillow, numpy).

## Còn tạm, cần thay trên Mac
1. **Nhạc nền đang là nhạc tạm** (tự tổng hợp). Thay bằng nhạc không lời từ thư viện: sửa phần `music.wav` trong build.py, giữ nguyên cách ducking (0.08 khi có giọng nói, 0.7 ở đoạn clip lẻ).
2. **Font đang là Inter Display.** Đổi sang SF Compact (style `giang`).
3. Khung 9:16 đang cắt chính giữa; kiểm tra các clip lẻ có bị lệch người ra khỏi khung không.

## Chưa làm
- **Tách Hinh/Source** trong 3 thư mục 08.12: connector Drive không có quyền move. Dùng Claude in Chrome hoặc token `drive_dl.py`. Chỉ di chuyển, không xoá.
- **Chép vào ổ truong hdd**: kiểm tra `df -h /Volumes/*`, đủ chỗ thì chép footage 08.12 và bản dựng (chỉ copy).

## Phải hỏi user trước khi render bản cuối
1. Đăng kênh BJJ Đà Nẵng hay Thành sợ Vợ?
2. An là học viên của phòng hay khách? Nếu là khách thì phải xin quyền hình.
3. HLV lớp là ai?

Việc phụ (chỉ làm khi user đồng ý): đổi tên thư mục theo chuẩn `YYYY-MM-DD_Hệ_Nhóm_HLV`.
