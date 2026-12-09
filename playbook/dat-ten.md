# Quy tắc đặt tên

Tên file là **dữ liệu**. Đặt tên đúng thì người và máy đều tìm được file sau 10 năm mà không cần hỏi ai.

## Quy tắc chung

- Chỉ dùng chữ không dấu, số, `-` và `_`. **Không dấu tiếng Việt, không khoảng trắng.**
- Ngày tháng luôn viết theo kiểu `YYYY-MM-DD` hoặc `YYYY-MM` để sắp xếp đúng thứ tự.
- **DIT đổi tên lúc nhập dữ liệu. Sau đó không ai được đổi tên file gốc.**

## Thư mục dự án

```
YYYY-MM_Ten-Du-An
ví dụ: 2026-12_Gala-Cuoi-Nam
```

## File footage gốc

```
D<ngày>_CAM-<máy>_<tên gốc của máy quay>.<đuôi>
ví dụ: D2_CAM-A_C0034.MP4
```

- `D<ngày>`: ngày thứ mấy của dự án (D1, D2…), không phải ngày lịch.
- `CAM-<máy>`: A, B, C… hoặc `DRONE`, `PHONE`, `AUDIO`.
- Giữ nguyên tên gốc của máy quay để truy ngược về thẻ nhớ.

## File proxy

```
<tên file gốc, bỏ đuôi>_proxy.mov
ví dụ: D2_CAM-A_C0034_proxy.mov
```

## File xuất

```
<Du-An>_<Loai>_<Ti-le>_v<số>.mp4
ví dụ: Gala-Cuoi-Nam_Recap-D2_16x9_v03.mp4
       Gala-Cuoi-Nam_Reel-Khai-Mac_9x16_v01.mp4
```

- Phiên bản tăng dần `v01, v02…`. **Không dùng** `final`, `final2`, `real-final`.
- Bản được duyệt chuyển vào `04_Final/`. Vị trí thư mục cho biết bản nào là bản cuối, không phải tên file.
