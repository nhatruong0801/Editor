# Repo Editor — hệ thống hậu kỳ tự vận hành

Đây là hệ thống làm video cho mọi ngách, gồm 3 tầng:

1. `hien-phap.md` — luật bất biến. Không sửa khi người dùng chưa yêu cầu rõ ràng.
2. `playbook/` + `recipes/` — quy trình chuẩn và công thức từng ngách.
3. `pipeline/` — script Python + FFmpeg chạy các công đoạn.

## Khi người dùng muốn dựng clip

Dùng skill `dung-clip` (`.claude/skills/dung-clip/SKILL.md`), đi đủ các bước, không bỏ qua cổng nào.

## Quy tắc khi sửa repo

- Không bao giờ đưa file media hoặc hồ sơ dự án (`projects/*` trừ `_mau`) vào Git. `.gitignore` đã chặn; không được dùng `git add -f` để vượt qua.
- Không ghi mật khẩu hay thông tin truy cập vào repo.
- Đổi công cụ thì không đổi đầu vào/đầu ra của công đoạn.
- Mở ngách mới bằng cách thêm file trong `recipes/`, không viết quy trình mới.
- Mọi script phải chạy lại được an toàn và không ghi đè footage gốc.
- Dựng bản thô bằng `pipeline/dung_tho.py`, không tự gọi FFmpeg.
- Sửa bất cứ gì trong `pipeline/`: chạy `python3 tests/test_pipeline.py` trước và sau. Test hỏng thì không commit. Tính năng mới phải có test.
- Không bao giờ đổi tên file gốc của máy quay.
- Người dùng giao tiếp bằng tiếng Việt.
