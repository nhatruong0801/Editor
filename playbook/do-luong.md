# Đo lường

> Không đo được thì không biết hệ thống đang tốt lên hay xấu đi (Hiến pháp, Điều 4).
> Số liệu được ghi **tự động** khi chạy `ingest.py` và `qc.py --du-an`. Xem báo cáo: `python3 pipeline/so_lieu.py`

## 4 chỉ số chính

| Chỉ số | Ý nghĩa | Mục tiêu ban đầu | Nguồn |
|---|---|---|---|
| **Đạt kiểm tra lần đầu** | % sản phẩm qua `qc.py` ngay lần chạy đầu tiên | ≥ 80% | `so-lieu-qc.csv` |
| **Phiên bản / sản phẩm** | Trung bình phải xuất bao nhiêu bản (v01, v02...) mới xong | ≤ 2 | `so-lieu-qc.csv` |
| **Giờ từ footage đến bản đạt** | Từ lúc nhập footage đến bản đầu tiên đạt kiểm tra | Đặt sau 5 dự án đầu | `ingest-log.csv` + `so-lieu-qc.csv` |
| **Lỗi hay gặp** | Tiêu chí kiểm tra bị trượt nhiều nhất | Giảm dần | `so-lieu-qc.csv` |

Mục tiêu ban đầu là phỏng đoán. Sau 5 dự án, đặt lại mục tiêu theo số liệu thật và ghi vào `nhat-ky-cai-tien.md`.

## Nhịp rà soát

| Khi nào | Làm gì | Ai |
|---|---|---|
| Đóng mỗi dự án | Chạy `so_lieu.py --du-an ...`, ghi 1 bài học | Lead |
| Mỗi tháng | Chạy `so_lieu.py` cho mọi dự án. Lỗi nào lặp lại ≥ 3 lần → sửa công thức hoặc checklist | Trưởng hậu kỳ |
| Mỗi năm | Rà soát hằng năm trong `nhat-ky-cai-tien.md` | Người sáng lập + Trưởng hậu kỳ |

## Quy tắc

- Số liệu dùng để **sửa hệ thống**, không dùng để phạt cá nhân (Hiến pháp, Điều 5.1).
- Lỗi lặp lại là dấu hiệu công thức hoặc checklist còn thiếu, không phải người làm kém.
