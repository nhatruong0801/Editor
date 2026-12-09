# Kịch bản vận hành event nhiều ngày

> Mẫu chuẩn: đội 4 người hậu kỳ, footage 4K, khoảng 2TB trong 4 ngày, event khoảng 100 người.
> Đổi con số cho từng dự án, giữ nguyên cấu trúc.

## Bước 1 — Tính toán trước khi chọn công cụ

| Chỉ số | Cách tính | Ví dụ |
|---|---|---|
| Dữ liệu mỗi ngày | Tổng ÷ số ngày | 2TB ÷ 4 = 500GB |
| Thời gian upload 1 ngày | GB × 8 ÷ Mbps ÷ 3.6 | 500GB ở 100Mbps ≈ 11 giờ ❌ |
| Thời gian copy vào SSD | Khoảng 30–60 phút cho 500GB | ✅ |
| Dung lượng cần mang | Tổng × 3 × 1.5 | ≈ 9–10TB |

**Kết luận mặc định:** footage gốc 4K xử lý tại chỗ. Cloud chỉ chở file nhẹ.

## Bước 2 — Phân vai

Xem `vai-tro.md`: Lead, DIT, Editor A (video dài), Editor B (video ngắn).

## Bước 3 — Phần cứng

- 2× SSD 4TB (Master 1, Master 2)
- 1× HDD 8TB (bản thứ 3, để nơi khác)
- Mỗi editor 1 SSD 1–2TB chứa proxy
- Đầu đọc thẻ chính + dự phòng, ổ cắm nối dài, bộ lưu điện cho máy DIT

## Bước 4 — Nhịp vận hành mỗi ngày

| Giờ | Việc | Ai |
|---|---|---|
| 07:30 | Họp brief 10 phút: hôm nay quay gì, giao gì | Lead |
| 12:00 | Lấy thẻ đợt 1 → nhập dữ liệu → proxy | DIT |
| 12:30 | Dựng clip ngắn buổi sáng | Editor B |
| 15:00 | Giao reel đầu tiên trong ngày | Lead |
| 18:00 | Lấy thẻ đợt 2 | DIT |
| 21:00 | Nộp bản recap | Editor A |
| 22:30 | Giao recap. Kiểm tra đủ 3 bản backup | Lead, DIT |
| 23:00 | Họp 5 phút: hôm nay hỏng ở đâu, sửa gì cho ngày mai | Cả đội |

## Bước 5 — Ngày 0: diễn tập (bắt buộc)

- [ ] Đo tốc độ mạng thật tại venue (upload và download)
- [ ] Copy thử một thẻ đầy, đo thời gian, kiểm tra checksum
- [ ] Dựng thử một reel 30 giây đi qua toàn bộ quy trình
- [ ] Diễn tập sự cố: một SSD hỏng, một editor nghỉ đột xuất, mất điện. Ai làm gì?

## Rủi ro chính

| Rủi ro | Phòng ngừa |
|---|---|
| Format thẻ trước khi backup xong | Chỉ DIT được trả thẻ, sau khi checksum OK trên 2 ổ |
| Laptop không dựng nổi 4K | Dựng hoàn toàn trên proxy |
| Ổ hỏng hoặc bị mất | 3-2-1 |
| Lead thành nút thắt khi duyệt | Tiêu chuẩn duyệt viết sẵn trong brief, việc nhỏ editor tự quyết |
