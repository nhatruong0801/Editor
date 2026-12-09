# Công thức ngách

Mỗi ngách là **một file**. Muốn mở ngách mới: copy `_mau.yaml`, đổi tên, điền nội dung. Không cần viết lại quy trình.

| File | Ngách | Tín hiệu máy dùng để chọn cảnh |
|---|---|---|
| `cong-nghe.yaml` | Công nghệ | lời nói, cảnh cắt |
| `lifestyle.yaml` | Lifestyle | lời nói, cảnh cắt, độ ồn |
| `recap.yaml` | Recap | cảnh cắt, độ ồn, lời nói |
| `event.yaml` | Event / Aftermovie | cảnh cắt, độ ồn, lời nói, beat |
| `highlight.yaml` | Highlight | độ ồn, cảnh cắt, chuyển động, beat |
| `vlog.yaml` | Vlog | lời nói, cảnh cắt |
| `vo-thuat.yaml` | Võ thuật | chuyển động, độ ồn, cảnh cắt |
| `nhac.yaml` | Nhạc / Biểu diễn | beat, cảnh cắt, độ ồn |
| `phong-van.yaml` | Phỏng vấn / Talking head | lời nói, cảnh cắt |

## Các tín hiệu máy hiểu (`tin_hieu`)

| Tín hiệu | Ý nghĩa | Cần cài thêm |
|---|---|---|
| `canh_cat` | Thời điểm chuyển cảnh | Không (FFmpeg) |
| `chuyen_dong` | Đoạn có nhiều chuyển động | Không (FFmpeg) |
| `do_on` | Đoạn âm thanh to: vỗ tay, hò reo, va chạm | Không (FFmpeg) |
| `loi_noi` | Chép lời có mốc thời gian | `faster-whisper` hoặc `openai-whisper` |
| `beat` | Nhịp nhạc | `librosa` |

## Quy tắc viết

- Giữ định dạng **phẳng**: mỗi dòng một khóa, danh sách viết trên một dòng `[a, b]`.
- Khóa có ghi `# (*)` là khóa máy đọc. Đổi tên khóa này phải sửa cả `pipeline/`.
- Tiêu chí "đẹp", "có cảm xúc" phải viết lại thành mô tả cụ thể (Hiến pháp, Điều 4.2).
- Mỗi lần sửa công thức, ghi lý do vào `playbook/nhat-ky-cai-tien.md`.
