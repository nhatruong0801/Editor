# Nhật ký cải tiến

> Mỗi dự án trả lại ít nhất **một bài học** (Hiến pháp, Điều 5.3).
> Mỗi bài học phải dẫn tới một thay đổi cụ thể trong playbook, công thức hoặc pipeline. Bài học không dẫn tới thay đổi nào chỉ là lời than.

| Ngày | Dự án | Chuyện gì xảy ra | Nguyên nhân gốc (quy trình thiếu gì) | Đã sửa ở đâu | Người sửa |
|---|---|---|---|---|---|
| 2026-12-09 | Khởi tạo hệ thống | Chưa có quy trình viết ra | — | Tạo Hiến pháp, playbook, 8 công thức ngách, pipeline nền | Claude |
| 2026-12-09 | Rà soát điểm mù | Repo công khai có thể lộ lời phỏng vấn; chưa có quy định đồng ý, bản quyền; chưa đo lường | Thiếu luật về quyền và dữ liệu, thiếu số liệu | Hiến pháp Điều 1.5 + Điều 8, `quyen-va-du-lieu.md`, `do-luong.md`, chặn `projects/` khỏi Git | Claude |
| 2026-12-09 | Thử nghiệm dựng bản thô | Âm lượng ra -15,2 LUFS dù đã chuẩn hóa; Whisper bịa lời trên đoạn chỉ có nhạc | `loudnorm` của FFmpeg hụt với clip ngắn; Whisper không tự lọc | `dung_tho.py` đo–bù–đo lại; bộ lọc độ tin cậy trong `analyze.py` | Claude |

## Rà soát hằng năm

| Năm | Công cụ đã lỗi thời | Công thức không còn hiệu quả | Kiểm tra checksum kho lưu trữ (5%) | Diễn tập vắng mặt | Ghi chú |
|---|---|---|---|---|---|
| 2027 | | | | | |
