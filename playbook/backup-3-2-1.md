# Quy tắc giữ dữ liệu 3-2-1

> **3** bản sao · trên **2** loại phương tiện · **1** bản ở nơi khác

## Trong lúc sản xuất

| Bản | Phương tiện | Vị trí | Khi nào có |
|---|---|---|---|
| Master 1 | SSD | Bàn làm việc của DIT | Ngay khi nhập thẻ |
| Master 2 | SSD (khác ổ) | Bàn làm việc của DIT | Ngay khi nhập thẻ, cùng lúc với Master 1 |
| Bản thứ 3 | HDD | **Nơi khác** (khách sạn, xe, văn phòng) | Cuối mỗi ngày |

## File dự án dựng (Premiere, Resolve, CapCut...)

File dự án chứa hàng chục giờ công dựng, được bảo vệ như footage (Hiến pháp, Điều 1.5):

- Lưu trong `02_Assets/du-an-dung/` của thư mục media dự án, **không** lưu trên Desktop.
- Bật tự lưu của phần mềm dựng: mỗi 5–10 phút.
- Cuối mỗi ngày làm việc: copy file dự án sang Master 2 và ổ bản thứ 3 cùng lúc với footage.
- Đặt tên theo phiên bản: `<Du-An>_<Loai>_v03.prproj`, không ghi đè phiên bản cũ.

## Sau dự án

| Bản | Phương tiện | Vị trí |
|---|---|---|
| Lưu trữ 1 | HDD hoặc NAS | Văn phòng |
| Lưu trữ 2 | HDD hoặc LTO | Nơi khác |
| Lưu trữ 3 | Cloud lạnh (bất kỳ nhà cung cấp nào) | Cloud |

## Dung lượng cần chuẩn bị

```
Dung lượng tối thiểu = Dung lượng footage dự kiến × 3 × 1.5 (dư phòng)
ví dụ: 2TB footage → 2 × 3 × 1.5 = 9TB, chuẩn bị khoảng 10TB
```

## Chu kỳ di chuyển kho lưu trữ

- Ổ cứng có tuổi thọ khoảng 5–7 năm. **Tối đa 5 năm phải chuyển sang phương tiện mới** (Hiến pháp, Điều 1.4).
- Mỗi năm kiểm tra checksum ngẫu nhiên 5% số file lưu trữ. Ghi kết quả vào `nhat-ky-cai-tien.md`.

## Cloud dùng cho việc gì

Cloud (Drive, Frame.io…) **không** dùng để chuyển footage gốc 4K trong lúc sản xuất, vì mạng thường không đủ nhanh:

```
Thời gian upload (giờ) ≈ Dung lượng (GB) × 8 ÷ Tốc độ upload (Mbps) ÷ 3.6
ví dụ: 500GB ở 100Mbps ≈ 11 giờ
```

Cloud dùng cho: bản review, bản giao, tài liệu, proxy (nếu cần làm từ xa).
