# Editor — Hệ thống hậu kỳ tự vận hành

> Mục tiêu: một dây chuyền làm video **không phụ thuộc vào một người, một máy hay một phần mềm**.
> Chạy được cho 1 clip hay 100 clip, cho mọi ngách, và sống lâu hơn người tạo ra nó.

## Ba tầng của hệ thống

| Tầng | Nằm ở đâu | Ai giữ | Đổi khi nào |
|---|---|---|---|
| **1. Hiến pháp** | [`TOM-TAT.md            Tóm tắt trạng thái + toàn bộ lệnh (đọc đầu tiên)
hien-phap.md`](hien-phap.md) | Người sáng lập + hội đồng | Gần như không bao giờ |
| **2. Playbook** | [`playbook/`](playbook/) + [`recipes/`](recipes/) | Trưởng hậu kỳ | Rà soát mỗi quý |
| **3. Máy chạy** | [`pipeline/`](pipeline/) | Người phụ trách kỹ thuật | Khi có công cụ tốt hơn |

Công cụ (Premiere, Resolve, Drive, GitHub, Claude…) là **lớp thay được**. Tài liệu ở đây mô tả *công đoạn*, không mô tả *nút bấm*.

## Bắt đầu nhanh

```bash
# 1. Tạo dự án mới theo khung chuẩn
python3 pipeline/new_project.py --ten "Gala-Cuoi-Nam" --ngach event

# 2. Nhập dữ liệu từ thẻ nhớ (copy có checksum vào 2 ổ, đổi tên, ghi log)
python3 pipeline/ingest.py --nguon /Volumes/CARD_A --ngay 1 --may A \
    --dich /Volumes/MASTER_1 /Volumes/MASTER_2 --du-an projects/2026-12_Gala-Cuoi-Nam

# 3. Chạy dây chuyền: proxy → phân tích → kiểm tra chất lượng
python3 pipeline/run.py --du-an projects/2026-12_Gala-Cuoi-Nam --media /Volumes/MASTER_1/2026-12_Gala-Cuoi-Nam
```

Chi tiết: [`pipeline/README.md`](pipeline/README.md).

## Dữ liệu nằm ở đâu

| Thứ | Nơi |
|---|---|
| Luật, quy trình, công thức, script | GitHub (repo này) |
| Hồ sơ dự án, bản review, bản giao | Google Drive: **Editor - He thong hau ky** |
| Footage gốc, file dự án dựng | Ổ Master theo 3-2-1 |

Hồ sơ dự án **không bao giờ** lên GitHub (`.gitignore` đã chặn `projects/`).

## Bản đồ thư mục

```
hien-phap.md          Luật bất biến
playbook/             Quy trình chuẩn (người đọc)
  00-xuong-song.md      11 công đoạn chung cho mọi ngách
  vai-tro.md            Ai làm gì, ai quyết gì
  dat-ten.md            Quy tắc đặt tên
  backup-3-2-1.md       Quy tắc giữ dữ liệu
  checklist-dit.md      Checklist người giữ dữ liệu
  checklist-giao-hang.md  Cổng kiểm tra trước khi giao
  su-kien-nhieu-ngay.md Kịch bản vận hành event (4 người, 4K, nhiều ngày)
  ke-nhiem.md           Kế nhiệm và diễn tập vắng mặt
  quyen-va-du-lieu.md   Giấy đồng ý, bản quyền, dữ liệu cá nhân
  nguoi-moi.md          Lộ trình 90 ngày đầu của người mới
  do-luong.md           4 chỉ số và nhịp rà soát
  nhat-ky-cai-tien.md   Mỗi dự án trả lại một bài học
recipes/              Công thức ngách (người và máy cùng đọc)
pipeline/             Script tự động (Python + FFmpeg)
tests/                Bộ test tự động: chạy trước và sau mỗi lần sửa script
requirements.txt      Thư viện tùy chọn, ghim phiên bản đã test
.github/workflows/    GitHub tự chạy bộ test mỗi lần đẩy code
projects/_mau/        Khung một dự án
```

## Lộ trình

| Giai đoạn | Kết quả | Trạng thái |
|---|---|---|
| 1. Viết ra | Hiến pháp, playbook, công thức 8 ngách | ✅ Có khung |
| 2. Tự động phần kỹ thuật | Nhập dữ liệu, proxy, phân tích, QC | 🟡 Script nền đã có |
| 3. Tự động chọn cảnh và lắp ghép | Chép lời, ghép âm thanh, dựng bản thô từ câu đã chọn | 🟡 Có script, chưa thử footage thật |
| 4. Chạy theo lô | 1–100 clip, duyệt mẫu | ⬜ Chưa làm |

> **Đừng tự động hóa một quy trình chưa từng được viết ra.**
