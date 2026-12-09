# Checklist DIT — người giữ dữ liệu

> Vai trò này **không được phép trống** khi đang sản xuất. Ai cũng phải làm theo được checklist này.

## Trước buổi quay

- [ ] Master 1, Master 2, ổ bản thứ 3 còn đủ dung lượng cho cả ngày (xem công thức trong `backup-3-2-1.md`)
- [ ] Đầu đọc thẻ chính và đầu đọc dự phòng hoạt động
- [ ] Máy DIT cắm sạc, có bộ lưu điện nếu có thể
- [ ] Thư mục dự án đã tạo bằng `pipeline/new_project.py`
- [ ] Đã nhận shot list từ Lead

## Mỗi lần nhận thẻ

- [ ] Ghi nhận thẻ: của máy nào, ai giao, lúc mấy giờ
- [ ] Chạy `pipeline/ingest.py` vào **cả Master 1 và Master 2**
- [ ] Script báo **🟢** (checksum OK cho mọi file của thẻ, kể cả XML và file phụ, trên cả 2 ổ)
- [ ] Ghi số ROLL script vừa đặt lên nhãn thẻ (ví dụ D1 / CAM-A / ROLL-02)
- [ ] Mở ngẫu nhiên 1–2 file để xem có phát được không
- [ ] **Chỉ khi tất cả các mục trên đạt:** dán nhãn "ĐÃ BACKUP" lên thẻ và trả cho quay phim
- [ ] Chạy proxy (`pipeline/run.py` hoặc `pipeline/proxy.py`)

## Cuối ngày

- [ ] Đồng bộ Master 1 sang ổ bản thứ 3
- [ ] Mang ổ bản thứ 3 đến nơi khác
- [ ] Kiểm tra `ingest-log.csv` đầy đủ, không có dòng nào báo lỗi
- [ ] Báo cáo cho Lead: số thẻ, số GB, dung lượng còn trống, sự cố nếu có

## Khi có sự cố

| Sự cố | Làm gì |
|---|---|
| Checksum sai | **Không format thẻ.** Copy lại file đó. Nếu vẫn sai, cách ly thẻ và báo Lead |
| Thẻ không đọc được | Thử đầu đọc dự phòng. Không ghi gì lên thẻ. Cách ly và báo Lead |
| Hết dung lượng | Dừng nhận thẻ mới, báo Lead ngay |
| Ổ Master hỏng | Vẫn còn 2 bản kia. Thay ổ mới và copy lại từ bản còn lại |
