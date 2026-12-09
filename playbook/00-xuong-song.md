# Xương sống — 11 công đoạn chung cho mọi ngách

Mọi video, từ reel 15 giây đến aftermovie 5 phút, đều đi qua cùng 11 công đoạn.
Điểm khác nhau giữa các ngách **chỉ nằm trong công thức** (`recipes/<ngach>.yaml`).

| # | Công đoạn | Đầu vào | Đầu ra (tiêu chuẩn) | Người chịu trách nhiệm | Máy làm được |
|---|---|---|---|---|---|
| 1 | **Brief** | Yêu cầu khách | `brief.md` đã điền đủ, có công thức ngách | Lead | 🟡 Claude soạn nháp |
| 2 | **Quay** | Brief, shot list | Thẻ nhớ đầy | Quay phim | ❌ |
| 3 | **Nhập dữ liệu** | Thẻ nhớ | 2 bản checksum OK, đã đổi tên, log ghi đủ | DIT | ✅ `ingest.py` |
| 4 | **Proxy** | File gốc | Proxy 1080p cho từng file | DIT | ✅ `proxy.py` |
| 5 | **Phân tích** | Proxy | Cảnh cắt, lời thoại, beat, độ ồn → `analysis/*.json` | Máy | ✅ `analyze.py` |
| 6 | **Chọn cảnh** | Phân tích + công thức | Danh sách đoạn chọn (selects) | Editor | 🟡 Giai đoạn 3 |
| 7 | **Lắp ghép** | Selects + công thức | Bản dựng thô | Editor | 🟡 Giai đoạn 3 |
| 8 | **Hoàn thiện** | Bản thô | Màu, âm thanh, phụ đề, đồ họa | Editor | 🟡 Phụ đề, âm lượng |
| 9 | **Kiểm tra** | Bản hoàn thiện | Qua `checklist-giao-hang.md` | Máy + Lead | ✅ `qc.py` + người duyệt |
| 10 | **Giao** | Bản đạt | File cuối trên kho giao hàng | Lead | ✅ |
| 11 | **Lưu trữ + rút kinh nghiệm** | Toàn bộ dự án | 3-2-1 + một dòng trong nhật ký cải tiến | DIT + Lead | 🟡 |

## Quy tắc chuyển giao

- Một công đoạn **chỉ được bắt đầu** khi công đoạn trước đã đạt tiêu chuẩn đầu ra.
- Người nhận được quyền **trả lại** nếu đầu vào chưa đạt chuẩn.
- Mọi đầu ra nằm ở vị trí cố định trong thư mục dự án (xem `projects/_mau/`).

## Ba cổng con người không được bỏ qua

1. **Brief** — chưa có brief thì chưa quay.
2. **Format thẻ** — chưa đủ 2 bản checksum thì không format.
3. **Giao hàng** — chưa qua cổng kiểm tra thì không giao.
