# Checklist dự án

## Trước khi quay
- [ ] Brief đã điền đủ và được Lead duyệt
- [ ] Đã chọn công thức ngách
- [ ] Đã có giấy đồng ý của người được phỏng vấn / thông báo quay phim tại event (`playbook/quyen-va-du-lieu.md`)
- [ ] Brief ghi rõ khách có cho gửi dữ liệu ra dịch vụ bên ngoài (cloud, AI) không
- [ ] Đã tạo thư mục media trên Master 1, Master 2
- [ ] Ổ cứng đủ dung lượng (footage dự kiến × 3 × 1.5)
- [ ] Đã diễn tập (với event nhiều ngày — xem `playbook/su-kien-nhieu-ngay.md`)

## Trong lúc sản xuất
- [ ] Mọi thẻ nhớ đều được nhập bằng `ingest.py`, log đầy đủ
- [ ] Bản thứ 3 được mang đi nơi khác mỗi cuối ngày
- [ ] File dự án dựng được backup mỗi cuối ngày
- [ ] Proxy và phân tích đã chạy (`run.py`)

## Giao hàng
- [ ] Mọi file giao đã qua `qc.py`
- [ ] Phần người kiểm tra trong `playbook/checklist-giao-hang.md` đã xong
- [ ] Mọi nhạc, font, hình bên thứ ba đã có trong `02_Assets/giay-phep.csv`
- [ ] Không còn người đã yêu cầu không quay xuất hiện trong clip
- [ ] Bản cuối nằm trong `04_Final/`
- [ ] Link giao hàng đã ghi vào `links.md`

## Đóng dự án
- [ ] Lưu trữ 3-2-1 xong, ghi vị trí các ổ vào `links.md`
- [ ] Đã ghi ít nhất một bài học vào `playbook/nhat-ky-cai-tien.md`
- [ ] Nếu cần, đã sửa công thức ngách theo bài học
