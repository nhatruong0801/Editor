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

## Hồ sơ dự án cũng phải có 3 bản

Hồ sơ dự án (`projects/<du-an>/`: brief, `ingest-log.csv` chứa checksum, lời thoại, danh sách dựng, số liệu)
**không lên GitHub** vì có dữ liệu khách hàng. Nếu chỉ nằm trên laptop thì laptop hỏng là mất luôn bằng chứng
checksum của footage.

- `ingest.py` tự chép hồ sơ sang `<ổ>/<du-an>/Ho-So/` trên mọi ổ đích sau mỗi lần nhập thẻ.
- Cuối mỗi ngày làm việc chạy thêm:
  ```bash
  python3 pipeline/luu_ho_so.py --du-an projects/<du-an> --dich /Volumes/MASTER_1 /Volumes/MASTER_2
  ```
- File đã đổi không bị ghi đè mất: bản cũ nằm trong `Ho-So/_ban-cu/<thời gian>/`.

## Kiểm tra toàn vẹn kho (fixity check)

Ổ cứng hỏng **âm thầm**: file vẫn còn, dung lượng vẫn đúng, nhưng nội dung đã sai. Không kiểm tra thì chỉ biết khi cần dùng.

| Khi nào | Lệnh |
|---|---|
| Mỗi 6 tháng, với mọi ổ lưu trữ | `python3 pipeline/kiem_tra_kho.py --du-an projects/<du-an> --o /Volumes/<ổ>` |
| Sau khi chuyển kho sang ổ mới (Hiến pháp 1.4) | Như trên, với ổ mới. **Chỉ xóa ổ cũ khi ổ mới báo 🟢** |
| Trước khi xóa footage trên bất kỳ ổ nào | Kiểm tra các ổ còn lại trước |

Ổ báo 🔴: không xóa bản nào khác. Chép lại file lỗi từ ổ còn đúng, rồi kiểm tra lại.
