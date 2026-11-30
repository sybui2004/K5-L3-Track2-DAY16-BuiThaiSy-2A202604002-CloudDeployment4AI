# Checklist Day 16

> [!IMPORTANT]
> **Thu hồi tài nguyên là bước bắt buộc, kể cả khi dừng giữa chừng.** Chọn [lệnh cleanup đúng nhánh](README.md) và giữ `.states/` đến khi thấy `cleanup_ok lab=...`.

## CP0 · Setup

- [ ] Docker và CLI chạy được. Phiên đăng nhập trỏ tới đúng tài khoản cloud của bạn.
- [ ] Đã chọn đúng một cloud và một phương thức deploy. Đã ghi tên lab, Region và project nếu dùng Google Cloud.
- [ ] `app/read_key.py .env --settings` xác nhận đúng provider và model. Key API có sẵn trong `.env` hoặc môi trường shell.

## CP1 · Deploy

- [ ] Đã tự tạo secret chứa key LLM (AWS: `create-secret`; Google Cloud: tạo khi deploy).
- [ ] Dịch vụ chạy trên ECS Fargate hoặc Cloud Run.
- [ ] Đã lưu release và image digest `sha256:...`.

## CP2 · Verify

- [ ] `verify` cho `status: ok` và đúng release, provider, model.
- [ ] `verify` có phản hồi chatbot và `request_id`.

## CP3 · Đối chiếu

- [ ] `chat_ok` trong CloudWatch hoặc Cloud Logging có cùng `request_id` và release.
- [ ] Báo cáo phân biệt quyền deploy và quyền runtime, chỉ ra nơi chứa key và đường request.

## CP4 · Cleanup và nộp

- [ ] Đã lưu bằng chứng trước khi dọn.
- [ ] Lệnh dọn đúng nhánh in `cleanup_ok lab=...`. Đã lưu dòng này cho đúng tên lab.
- [ ] AWS: đã xóa secret tự tạo và lưu đầu ra có `DeletionDate`.
- [ ] Đã điền báo cáo và kiểm tra bản nộp theo [SUBMISSION.md](SUBMISSION.md). Bằng chứng chỉ chứa dữ liệu mẫu và phần thông tin được phép chia sẻ.
