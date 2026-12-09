# Kế nhiệm và diễn tập vắng mặt

## Điểm sẵn sàng kế nhiệm

Chấm cho từng vai trò quan trọng, mỗi tiêu chí từ 0 đến 3 điểm:

| Tiêu chí | Điểm (0–3) |
|---|---|
| Vai trò được viết đầy đủ trong playbook, không nằm trong đầu ai | |
| Có người kế nhiệm nội bộ | |
| Người kế nhiệm đang được đào tạo thực tế (đã làm thay ít nhất một lần) | |
| Bàn giao trong 90 ngày được mà không gây khủng hoảng | |
| Thước đo thành công của vai trò là con số, không phải cảm giác | |

- **15 điểm:** sẵn sàng.
- **10–14 điểm:** chịu được khi vắng người, còn phải cải thiện.
- **Dưới 10 điểm:** điểm lỗi đơn. Phải sửa trước khi mở rộng quy mô.

## Bảng theo dõi

**Chấm lần đầu: 2026-12-09.** Hiện người sáng lập giữ mọi vai trò, chưa có ai được giao hay đào tạo.

| Vai trò | Người giữ | Người kế nhiệm | Viết ra | Có kế nhiệm | Đang đào tạo | Bàn giao 90 ngày | Thước đo số | **Tổng** |
|---|---|---|---|---|---|---|---|---|
| Lead / Producer | Người sáng lập | Chưa có | 2 | 0 | 0 | 0 | 2 | **4** 🔴 |
| DIT | Người sáng lập | Chưa có | 3 | 0 | 0 | 1 | 3 | **7** 🔴 |
| Editor A (video dài) | Người sáng lập | Chưa có | 2 | 0 | 0 | 0 | 2 | **4** 🔴 |
| Editor B (video ngắn) | Người sáng lập | Chưa có | 2 | 0 | 0 | 0 | 2 | **4** 🔴 |
| Trưởng hậu kỳ (giữ playbook) | Người sáng lập | Chưa có | 2 | 0 | 0 | 0 | 1 | **3** 🔴 |
| Người phụ trách pipeline | Người sáng lập (+ Claude) | Chưa có | 3 | 0 | 0 | 1 | 2 | **6** 🔴 |

Lý do chấm: DIT và pipeline được viết ra đầy đủ nhất (checklist, script có kiểm tra), nên điểm "viết ra" cao nhất. Mọi vai trò đều 0 ở cột kế nhiệm. **Toàn bộ hệ thống đang là một điểm lỗi đơn.**

## Chọn người theo năng lực

Không giao vai trò theo thâm niên, quan hệ hay "ai rảnh" (Hiến pháp, Điều 6.3). Mỗi ứng viên làm **bài thử** dưới đây, **chỉ dùng tài liệu trong repo, không được hỏi người sáng lập**. Đạt bài thử → được giao vai trò kế nhiệm và bắt đầu làm thay ở dự án tiếp theo.

| Vai trò | Bài thử | Đạt khi |
|---|---|---|
| **DIT** | Nhập 1 thẻ nhớ thật vào 2 ổ bằng `ingest.py`, theo `checklist-dit.md` | Log đủ, checksum OK, quyết định đúng lúc nào được trả thẻ, xử lý đúng khi được gài một file lỗi |
| **Editor B** | Từ 1 buổi phỏng vấn: chạy `/dung-clip`, chọn câu, ra 3 clip 9x16 | Cả 3 clip qua `qc.py` trong ≤ 2 phiên bản, đúng `cau_truc` của công thức |
| **Editor A** | Dựng recap 60–120 giây từ footage 1 ngày event theo công thức `recap` | Qua `qc.py`, có đủ `khoanh_khac_bat_buoc`, Lead duyệt không quá 1 lần sửa |
| **Lead** | Viết brief cho một dự án giả định, rồi duyệt 3 clip của người khác | Brief đủ mục, tiêu chí duyệt viết thành có/không; nhận xét bám tiêu chí, không cảm tính |
| **Trưởng hậu kỳ** | Đọc `so_lieu.py` của 3 dự án, đề xuất 1 sửa đổi công thức có lý do | Sửa đổi xuất phát từ số liệu, ghi vào `nhat-ky-cai-tien.md` |
| **Pipeline** | Chạy `kiem_tra_may.py` trên máy mới, sửa một lỗi giả lập trong script | Máy sẵn sàng; lỗi được sửa mà không đổi đầu vào/đầu ra công đoạn |

## Thứ tự ưu tiên giao vai

1. **DIT trước tiên.** Mất dữ liệu là lỗi không thể làm lại (Hiến pháp, Điều 1), và đây là vai dễ đào tạo nhất vì đã có checklist và script.
2. **Editor B.** Video ngắn có số lượng lớn nhất, và `/dung-clip` đã hỗ trợ nhiều nhất.
3. **Lead.** Giải phóng người sáng lập khỏi việc duyệt hằng ngày.
4. Các vai còn lại.

Sau mỗi lần giao vai, chấm lại bảng theo dõi và ghi ngày chấm.

## Diễn tập vắng mặt hằng năm

Mỗi năm một lần, chọn một vai trò và cho người giữ vai trò đó **vắng mặt 2 tuần** (hoặc ít nhất một dự án trọn vẹn):

1. Người kế nhiệm làm thay, **chỉ dùng playbook**, không được hỏi người vắng mặt.
2. Ghi lại mọi chỗ bị kẹt: tài liệu thiếu, mật khẩu không ai biết, quyết định không ai dám ra.
3. Mỗi chỗ kẹt trở thành một việc cần sửa trong playbook.
4. Ghi kết quả vào `nhat-ky-cai-tien.md`.

## Những thứ không được nằm trong đầu một người

- Mật khẩu và quyền truy cập: dùng trình quản lý mật khẩu chung của tổ chức, **không ghi vào repo này**.
- Liên hệ khách hàng và nhà cung cấp.
- Vị trí của mọi ổ lưu trữ.
- Cách chạy pipeline.
