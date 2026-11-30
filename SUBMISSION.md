# Nộp bài Day 16

> [!IMPORTANT]
> **Thu hồi tài nguyên cloud trước khi nộp.** Sau khi lưu kết quả và log, chạy [lệnh destroy đúng nhánh](README.md) và đưa dòng `cleanup_ok lab=...` vào báo cáo.

## Tệp nộp

Đây là bài cá nhân: mỗi học viên nộp báo cáo từ lượt chạy của chính mình.

Tạo `submission/REPORT.md` từ [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md). Nếu chưa có báo cáo, chạy từ thư mục gốc.

```bash
mkdir -p submission
cp -n REPORT_TEMPLATE.md submission/REPORT.md
```

Điền bằng chứng của một lượt chạy. Có thể trích một dòng terminal hoặc đính kèm ảnh đã che thông tin tài khoản khi cần.

| Mục | Nội dung cần giữ |
| --- | --- |
| Cấu hình | Cloud, cách deploy, tên lab, Region, release, provider và model |
| Deploy và verify | Dòng xác nhận deploy, image digest và kết quả `DAY16_SMOKE` |
| Log | Dòng `chat_ok` khớp `request_id` và release |
| Nhận xét | Danh tính deploy, runtime, luồng request và secret |
| Cleanup | Lệnh đã dùng, tên lab, bằng chứng hoàn tất và (AWS) kết quả xóa secret |
| L4 tự chọn | Kết quả `v1 → v2 → v1` nếu có |

## Tự kiểm trước khi nộp

1. Đối soát [CHECKLIST.md](CHECKLIST.md) và [RUBRIC.md](RUBRIC.md).
2. Giữ đoạn bằng chứng đủ để đối chiếu. Loại key, token, file `.env`, Terraform state và thông tin tài khoản riêng khỏi bản nộp.
3. Nộp báo cáo theo kênh và hạn giảng viên công bố. Nếu nộp bằng repo, kiểm tra báo cáo cùng tệp đính kèm trước khi gửi link.
