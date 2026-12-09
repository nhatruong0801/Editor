# Quy tắc đặt tên

Tên file là **dữ liệu**. Đặt tên đúng thì người và máy đều tìm được file sau 10 năm mà không cần hỏi ai.

## Luật số 1: không bao giờ đổi tên file gốc của máy quay

Nhiều định dạng (R3D, BRAW, AVCHD, XAVC của Sony) **hỏng hoặc mất metadata** khi bị đổi tên hay bị tách khỏi cấu trúc thư mục của thẻ.
`ingest.py` copy **nguyên vẹn** cả thẻ. Thông tin "ngày nào, máy nào, thẻ nào" nằm ở **đường dẫn thư mục**, không nằm ở tên file.

## Quy tắc chung (cho mọi thứ do mình đặt tên)

- Chỉ dùng chữ không dấu, số, `-` và `_`. **Không dấu tiếng Việt, không khoảng trắng.**
- Ngày tháng viết `YYYY-MM-DD` hoặc `YYYY-MM` để sắp xếp đúng thứ tự.

## Thư mục dự án

```
YYYY-MM_Ten-Du-An          ví dụ: 2026-12_Gala-Cuoi-Nam
```

## Footage gốc

```
01_Raw/D<ngày>/CAM-<máy>/ROLL-<nn>/<cấu trúc thẻ giữ nguyên>
ví dụ: 01_Raw/D2/CAM-A/ROLL-03/PRIVATE/M4ROOT/CLIP/C0001.MP4
```

- `D<ngày>`: ngày thứ mấy của dự án (D1, D2…), không phải ngày lịch.
- `CAM-<máy>`: A, B, C… hoặc `DRONE`, `PHONE`, `AUDIO`.
- `ROLL-<nn>`: thẻ thứ mấy của máy đó trong ngày. `ingest.py` tự đánh số.

## Mã clip

Hai thẻ có thể cùng chứa file `C0001.MP4` (bộ đếm của máy quay bị reset). Vì vậy mọi thứ sinh ra sau khi nhập
(phân tích, lời thoại, gợi ý cảnh, danh sách dựng) gọi clip bằng **mã clip duy nhất**:

```
D<ngày>_CAM-<máy>_R<roll>_<tên gốc>      ví dụ: D2_CAM-A_R03_C0001
```

## Proxy

```
09_Proxy/<cùng đường dẫn như 01_Raw>/<cùng tên gốc>.mov
ví dụ: 09_Proxy/D2/CAM-A/ROLL-03/PRIVATE/M4ROOT/CLIP/C0001.mov
```

Proxy **giữ nguyên tên và timecode** của file gốc để Premiere và Resolve tự nối lại với file gốc khi xuất bản cuối.

## File xuất

```
<Du-An>_<Loai>_<Ti-le>_v<số>.mp4
ví dụ: Gala-Cuoi-Nam_Recap-D2_16x9_v03.mp4
       Gala-Cuoi-Nam_Reel-Khai-Mac_9x16_v01.mp4
```

- Phiên bản tăng dần `v01, v02…`. **Không dùng** `final`, `final2`, `real-final`.
- Bản được duyệt chuyển vào `04_Final/`. Vị trí thư mục cho biết bản nào là bản cuối, không phải tên file.
