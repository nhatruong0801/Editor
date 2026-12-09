# Cổng kiểm tra trước khi giao

> Không sản phẩm nào được giao khi chưa qua cổng này (Hiến pháp, Điều 4.1).

## Phần máy kiểm tra — `pipeline/qc.py`

| Tiêu chí | Ngưỡng mặc định | Ghi đè trong công thức bằng |
|---|---|---|
| Độ to âm thanh (Integrated) | -14 LUFS ±1 cho mạng xã hội | `loudness_lufs` |
| Đỉnh âm (True Peak) | ≤ -1 dBTP | — |
| Khung đen kéo dài | Không quá 0.5 giây ở giữa video | — |
| Thời lượng | Nằm trong khoảng của công thức | `thoi_luong_giay` |
| Độ phân giải và tỉ lệ khung | Đúng định dạng xuất trong công thức | `dinh_dang_xuat` |
| Tên file | Đúng quy tắc `dat-ten.md` | — |

## Phần người kiểm tra

- [ ] 3 giây đầu có giữ được người xem không (đúng kiểu hook trong công thức)
- [ ] Phụ đề đúng chính tả, đúng tên riêng, không che mặt người
- [ ] Không có người lạ hoặc thông tin nhạy cảm không được phép xuất hiện
- [ ] Logo, tên thương hiệu, thông tin nhà tài trợ đúng
- [ ] Nhạc có bản quyền hoặc được phép dùng
- [ ] Đúng yêu cầu trong `brief.md`

## Chế độ duyệt mẫu (khi chạy theo lô)

- Lô dưới 10 clip: duyệt **100%**.
- Lô từ 10 clip trở lên: duyệt ngẫu nhiên theo `ty_le_duyet_mau` trong công thức (mặc định 10%, tối thiểu 3 clip).
- Nếu tỷ lệ lỗi trong mẫu vượt `nguong_loi_toi_da`: **dừng cả lô**, sửa công thức, chạy lại.

## Giao theo lô (từ 11 clip trở lên)

Không ai xem kỹ được 100 clip. Hiến pháp Điều 4.3: duyệt **mẫu ngẫu nhiên**, máy quyết định theo số liệu.

1. Mọi clip của lô qua `qc.py` (máy kiểm tra kỹ thuật).
2. Rút mẫu: `python3 pipeline/duyet_mau.py rut --du-an projects/<du-an> --lo <ten-lo> <các file>`
3. Người duyệt xem **từng clip trong mẫu** theo phần người kiểm tra ở trên, điền `dat` hoặc `loi` và ghi chú.
4. Kết luận: `python3 pipeline/duyet_mau.py ket-luan --du-an projects/<du-an> --lo <ten-lo>`
5. 🔴 vì lỗi mẫu: **không sửa tay từng clip**. Sửa vào công thức hoặc danh sách dựng, dựng lại cả lô, rút mẫu mới.

Mẫu do máy rút ngẫu nhiên và ghi lại, không ai được rút lại để chọn mẫu đẹp hơn.
