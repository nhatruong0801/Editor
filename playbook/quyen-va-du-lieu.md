# Quyền, đồng ý và dữ liệu

> Thực thi Hiến pháp, Điều 8. Áp dụng cho mọi dự án, mọi ngách.

## 1. Giấy đồng ý xuất hiện trong video

| Trường hợp | Cách lấy đồng ý | Ai lo |
|---|---|---|
| Người được phỏng vấn | Giấy đồng ý ký tên **trước khi quay** (mẫu bên dưới) | Lead |
| Khách mời event | Thông báo quay phim trên thư mời + bảng thông báo tại cửa + khu vực "không quay" | Lead + ban tổ chức |
| Người được quay cận mặt, nổi bật trong clip | Giấy đồng ý riêng hoặc xác nhận bằng tin nhắn có lưu lại | Lead |
| Trẻ em | Đồng ý của cha mẹ hoặc người giám hộ, **luôn luôn** | Lead |
| Người yêu cầu không quay | Ghi tên/đặc điểm vào brief, editor loại khỏi mọi clip | Lead → Editor |

Giấy đồng ý đã ký lưu trong thư mục `02_Assets/dong-y/` của dự án (trên ổ Master và Drive), **không lưu trên GitHub**.

### Mẫu giấy đồng ý (rút gọn)

```
Tôi, [họ tên], đồng ý cho [tên tổ chức] quay, ghi âm và sử dụng hình ảnh, giọng nói của tôi
trong [tên dự án] để đăng trên [nền tảng / mục đích], trong thời hạn [thời hạn hoặc "không thời hạn"].
Tôi có thể rút lại sự đồng ý này bằng cách báo cho [người liên hệ]; nội dung chưa đăng sẽ bị gỡ.
Ngày: ____  Chữ ký: ____  (Nếu dưới 18 tuổi: chữ ký cha mẹ/người giám hộ: ____)
```

> Mẫu này là khung tham khảo. Với hợp đồng thương mại lớn, nhờ người có chuyên môn pháp lý xem lại.

## 2. Bản quyền tài nguyên

Ghi vào `02_Assets/giay-phep.csv` của dự án: tên file, nguồn, loại giấy phép, link, ngày tải.

| Tài nguyên | Nguồn chấp nhận được |
|---|---|
| Nhạc | Thư viện có giấy phép (đã trả phí hoặc miễn phí có ghi rõ điều khoản), nhạc tự sản xuất, nhạc khách hàng cung cấp kèm quyền |
| Font | Font có giấy phép thương mại |
| Hình, video stock | Thư viện có giấy phép |
| Logo khách hàng, nhà tài trợ | Do khách hàng cung cấp |

Không rõ nguồn = không dùng.

## 3. Dữ liệu dự án nằm ở đâu

| Loại | Nơi lưu | Không bao giờ lưu ở |
|---|---|---|
| Hiến pháp, playbook, công thức, script | GitHub | — |
| Brief, checklist, log nhập dữ liệu, biên bản lời thoại, phụ đề, báo cáo kiểm tra | Thư mục dự án trên ổ Master + Drive | **GitHub** (đã chặn bằng `.gitignore`) |
| Footage, file dự án dựng, giấy đồng ý | Ổ Master theo 3-2-1, Drive cho bản giao | GitHub |
| Mật khẩu | Trình quản lý mật khẩu chung của tổ chức | Mọi nơi khác |

## 4. Gửi dữ liệu ra dịch vụ bên ngoài

Trước khi gửi âm thanh hoặc video ra cloud để chép lời, dùng AI, hay dùng công cụ online:

- [ ] Brief ghi rõ khách hàng **cho phép** hay **cấm**
- [ ] Nếu nội dung nhạy cảm (tài chính, y tế, nội bộ doanh nghiệp): mặc định chạy trên máy nội bộ
- [ ] Xóa bản tạm trên dịch vụ bên ngoài sau khi xong việc

## 5. Khi có người yêu cầu gỡ

1. Ghi nhận yêu cầu: ai, lúc nào, nội dung nào.
2. Gỡ khỏi mọi bản chưa đăng trong vòng 48 giờ.
3. Với bản đã đăng: báo Lead và khách hàng để quyết định gỡ hoặc chỉnh.
4. Ghi vào `nhat-ky-cai-tien.md` nếu nguyên nhân là quy trình đồng ý bị thiếu.
