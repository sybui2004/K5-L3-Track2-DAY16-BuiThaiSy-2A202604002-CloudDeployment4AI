# Rubric Day 16

Bài cá nhân, chấm riêng từng học viên. Core tối đa **100 điểm**. Giảng viên chấm theo bằng chứng trong báo cáo. AWS và Google Cloud dùng cùng rubric. CLI và Terraform cũng dùng cùng tiêu chí.

| ID | Mốc | Điểm | Cách chấm |
| --- | --- | ---: | --- |
| R1 | CP1 · Deploy | 25 | 5 điểm nếu ghi đúng cloud, cách deploy, tên lab và Region. 10 điểm nếu có bằng chứng dịch vụ chạy trên cloud. 10 điểm nếu ghi release và image digest đầy đủ. |
| R2 | CP2 · Verify | 30 | 5 điểm cho health đạt. 5 điểm cho đúng release, provider và model. 15 điểm cho câu trả lời thật từ `/chat`. 5 điểm cho `request_id` trong response. |
| R3 | CP3 · Đối chiếu log | 20 | 15 điểm khi dòng `chat_ok` đến từ cloud đã chọn và khớp `request_id`. 5 điểm cho release và số tool calls ghi đúng theo log. |
| R4 | CP3 · Giải thích | 10 | 5 điểm khi phân biệt đúng danh tính deploy và runtime. 5 điểm khi mô tả đúng đường request tới container và cách runtime nhận key từ secret do học viên tự tạo. |
| R5 | CP4 · Cleanup | 15 | 5 điểm cho đúng lệnh dọn và tên lab. 10 điểm khi có xác nhận hoàn tất hoặc bằng chứng tài nguyên của lượt chạy đã được thu hồi, gồm cả secret (AWS: đầu ra `delete-secret`). |

Các mục được chấm theo bằng chứng thực tế. Khi một bước bị chặn, ghi bước, thông báo lỗi và phần đã xác minh trong báo cáo. Phần thử phát hành và quay lui của L4 là tự chọn.
