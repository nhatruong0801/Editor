---
name: dung-clip
description: Dựng clip theo hệ thống hậu kỳ của repo Editor — tạo dự án, nhập footage có checksum, proxy, phân tích, chép lời, chọn câu, dựng bản thô, kiểm tra trước khi giao. Dùng khi người dùng gõ /dung-clip, hoặc nói "dựng clip", "edit clip", "làm clip phỏng vấn/event/highlight/vlog... theo flow".
---

# Dựng clip theo flow

Luôn làm theo `hien-phap.md` và `playbook/00-xuong-song.md`. Không bỏ qua cổng nào.

## Bước 0 — Hỏi đủ thông tin (một lần, gom lại một câu hỏi)

Chỉ hỏi những gì người dùng chưa nói:

1. **Ngách** — một file trong `recipes/` (phong-van, event, highlight, vlog, recap, lifestyle, cong-nghe, vo-thuat, nhac). Không có ngách phù hợp thì đề xuất tạo công thức mới từ `recipes/_mau.yaml`.
2. **Tên dự án.**
3. **Footage đang ở đâu** (thẻ nhớ hay thư mục có sẵn) và **ổ đích** (ít nhất 2 để đủ 3-2-1).
4. **Cần ra sản phẩm gì**: bao nhiêu clip, tỉ lệ khung, thời lượng, hạn giao.
5. **Âm thanh**: có thu bằng micro cài áo / máy ghi âm riêng không?
6. **Quyền và dữ liệu** (Hiến pháp, Điều 8): đã có giấy đồng ý chưa, có ai yêu cầu không quay, khách có cho gửi dữ liệu lên cloud/AI không. Chưa có giấy đồng ý thì vẫn dựng được bản nội bộ, nhưng **không được giao để đăng**.

## Bước 1 — Kiểm tra máy

`python3 pipeline/kiem_tra_may.py`. Thiếu FFmpeg thì dừng và hướng dẫn cài.

## Bước 2 — Tạo dự án và điền brief

`python3 pipeline/new_project.py --ten "..." --ngach ... --media <ổ 1> <ổ 2>`
Điền `projects/<du-an>/brief.md` từ thông tin bước 0, rồi cho người dùng xem lại. **Chưa có brief thì không làm tiếp.**

## Bước 3 — Nhập footage

`python3 pipeline/ingest.py --nguon ... --ngay N --may X --dich <ổ 1> <ổ 2> --du-an projects/<du-an>`
Chỉ báo người dùng được format thẻ / xóa nguồn khi script in 🟢. Nếu 🔴 thì dừng, làm theo `playbook/checklist-dit.md`.

Ghi âm riêng thì nhập thêm một lần với `--may AUDIO`.

## Bước 4 — Proxy, ghép âm thanh, phân tích, chép lời

1. `python3 pipeline/proxy.py --media <ổ 1>/<du-an>` — báo người dùng nếu có file VFR.
2. Nếu có ghi âm riêng: `python3 pipeline/sync_am_thanh.py --du-an projects/<du-an> --media <ổ 1>/<du-an>`. Video nào "không khớp" thì báo người dùng.
3. `python3 pipeline/run.py --du-an projects/<du-an> --media <ổ 1>/<du-an> --bo-proxy`
4. Nếu ngách có `loi_noi`: `python3 pipeline/xuat_loi.py --du-an projects/<du-an>`.

Chép lời có thể lâu: báo trước cho người dùng, chạy nền nếu được. Khách cấm gửi dữ liệu ra ngoài thì chỉ chạy trên máy nội bộ, không chạy trên cloud.

## Bước 5 — Chọn cảnh / chọn câu

- Đọc `goi-y-canh.csv` và (nếu có) `loi-thoai/bien-ban.md`, `loi-thoai/tat-ca-cau.csv`.
- Đọc công thức ngách: `hook`, `cau_truc`, `khoanh_khac_bat_buoc`, `thoi_luong_giay`.
- Đề xuất cho **mỗi clip** một danh sách đoạn theo đúng `cau_truc`, ghi rõ **mã clip** (ví dụ `D1_CAM-A_R01_C0001`), mốc bắt đầu–kết thúc, lý do chọn. Với phỏng vấn: câu mạnh nhất làm hook trong 3 giây đầu. Tổng thời lượng phải nằm trong `thoi_luong_giay`.
- Lời thoại do Whisper chép có thể sai hoặc bị bịa trên đoạn ồn: nói rõ với người dùng câu nào nghi ngờ.
- Cho người dùng duyệt danh sách trước khi dựng. Con người giữ gu (Hiến pháp, Điều 7).
- Khi đã duyệt: ghi lựa chọn vào cột `clip` (và `thu_tu` nếu cần) của `loi-thoai/tat-ca-cau.csv`, hoặc tạo `projects/<du-an>/danh-sach-dung.csv` với các cột `clip, thu_tu, file, bat_dau, ket_thuc`. Cột `file` là **mã clip**, không phải đường dẫn.

## Bước 6 — Dựng bản thô

**Luôn dùng script, không tự gọi FFmpeg** (để lần nào cũng ra kết quả giống nhau):

`python3 pipeline/dung_tho.py --du-an projects/<du-an> --media <ổ 1>/<du-an> --danh-sach <file csv>`

Thêm `--ti-le 16x9` nếu cần tỉ lệ khác công thức, `--khong-phu-de` nếu không gắn phụ đề.
Nói rõ đây là **bản thô cắt giữa khung**: người dùng phải xem để không cắt mất mặt người; màu, nhạc, đồ họa do editor làm tiếp.

## Bước 7 — Kiểm tra trước khi giao

`python3 pipeline/qc.py --du-an projects/<du-an> <ổ 1>/<du-an>/03_Review/*.mp4`
Sửa mọi mục ❌. Nhắc người dùng làm phần người kiểm tra trong `playbook/checklist-giao-hang.md`. Bản đạt chuyển sang `04_Final/`.

## Bước 8 — Đóng vòng

- Đánh dấu `projects/<du-an>/checklist.md`.
- Chạy `python3 pipeline/so_lieu.py --du-an projects/<du-an>` và báo số liệu cho người dùng.
- Hỏi người dùng một bài học từ dự án này và ghi vào `playbook/nhat-ky-cai-tien.md`. Nếu bài học đòi sửa công thức ngách, đề xuất sửa cụ thể.
- Nhắc chép hồ sơ dự án (`projects/<du-an>/`) lên Drive: **Editor - He thong hau ky/Du-An/<du-an>/Ho-So/**. Hồ sơ không bao giờ lên GitHub.

## Nếu phải sửa script trong lúc dựng

Chạy `python3 tests/test_pipeline.py` trước và sau khi sửa. Test hỏng thì không commit, báo người dùng.
