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
