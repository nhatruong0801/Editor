# Nhật ký cải tiến

> Mỗi dự án trả lại ít nhất **một bài học** (Hiến pháp, Điều 5.3).
> Mỗi bài học phải dẫn tới một thay đổi cụ thể trong playbook, công thức hoặc pipeline. Bài học không dẫn tới thay đổi nào chỉ là lời than.

| Ngày | Dự án | Chuyện gì xảy ra | Nguyên nhân gốc (quy trình thiếu gì) | Đã sửa ở đâu | Người sửa |
|---|---|---|---|---|---|
| 2026-12-09 | Khởi tạo hệ thống | Chưa có quy trình viết ra | — | Tạo Hiến pháp, playbook, 8 công thức ngách, pipeline nền | Claude |
| 2026-12-09 | Rà soát điểm mù | Repo công khai có thể lộ lời phỏng vấn; chưa có quy định đồng ý, bản quyền; chưa đo lường | Thiếu luật về quyền và dữ liệu, thiếu số liệu | Hiến pháp Điều 1.5 + Điều 8, `quyen-va-du-lieu.md`, `do-luong.md`, chặn `projects/` khỏi Git | Claude |
| 2026-12-09 | Thử nghiệm dựng bản thô | Âm lượng ra -15,2 LUFS dù đã chuẩn hóa; Whisper bịa lời trên đoạn chỉ có nhạc | `loudnorm` của FFmpeg hụt với clip ngắn; Whisper không tự lọc | `dung_tho.py` đo–bù–đo lại; bộ lọc độ tin cậy trong `analyze.py` | Claude |
| 2026-12-09 | Tự rà soát lần 2 | Script đổi tên file gốc, bỏ sót file phụ của thẻ, proxy đổi tên và mất timecode, nhập lại thẻ tạo file trùng, không có test | Thiết kế ban đầu sai so với chuẩn nghề DIT; không có cơ chế phát hiện hồi quy | `ingest.py` copy nguyên thẻ theo ROLL; proxy giữ tên và timecode; mã clip; bản sao công thức theo dự án; `tests/test_pipeline.py` (12 test); `nguoi-moi.md` | Claude |
| 2026-12-09 | Tự rà soát lần 3 | Hồ sơ dự án (log checksum) chỉ nằm trên laptop; Điều 4.3 duyệt mẫu có trong luật nhưng không có công cụ; không có cách phát hiện ổ hỏng âm thầm hay kiểm chứng chuyển kho; test chỉ chạy khi có người nhớ, thư viện không ghim phiên bản | Luật viết trước, hệ thống thực thi chưa có | `luu_ho_so.py` (ingest tự gọi), `duyet_mau.py`, `kiem_tra_kho.py`, `requirements.txt`, GitHub Actions chạy test; 17 test | Claude |

## Rà soát hằng năm

| Năm | Công cụ đã lỗi thời | Công thức không còn hiệu quả | Kiểm tra checksum kho lưu trữ (5%) | Diễn tập vắng mặt | Ghi chú |
|---|---|---|---|---|---|
| 2027 | | | | | |
