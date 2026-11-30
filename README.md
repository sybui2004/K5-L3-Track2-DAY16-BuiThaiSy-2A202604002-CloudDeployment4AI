# Day 16 · Triển khai chatbot trên cloud

> [!IMPORTANT]
> **Bắt buộc thu hồi tài nguyên cloud sau khi làm lab, kể cả khi deploy lỗi hoặc dừng giữa chừng.** Tài nguyên đã tạo có thể tiếp tục phát sinh chi phí. Lưu kết quả kiểm tra và log, rồi chạy đúng lệnh bên dưới từ thư mục gốc repo trước khi nộp bài.

**Chọn một cloud và một cách triển khai.** Tra lệnh deploy bạn đã chạy trong bảng, rồi dùng lệnh thu hồi trên cùng hàng. Bước đăng nhập bằng AWS CLI hoặc `gcloud` dùng chung cho cả hai cách.

| Cloud | Cách triển khai | Lệnh đã dùng để deploy | Lệnh thu hồi tương ứng |
| --- | --- | --- | --- |
| AWS | Terraform | `./aws/lab.sh deploy-tf v1` | `./aws/lab.sh destroy-tf` |
| AWS | CLI | `./aws/lab.sh deploy v1` | `./aws/lab.sh destroy` |
| Google Cloud | Terraform | `./gcp/lab.sh deploy-tf v1` | `./gcp/lab.sh destroy-tf` |
| Google Cloud | CLI | `./gcp/lab.sh deploy v1` | `./gcp/lab.sh destroy` |

Với Terraform, dùng `destroy-tf` để script chạy `terraform destroy` với đúng state của lượt deploy. Giữ nguyên thư mục clone, `.states/`, `LAB_NAME`, Region và AWS account hoặc Google Cloud project. Chờ dòng `cleanup_ok lab=...` rồi lưu làm bằng chứng. Nếu lệnh báo lỗi, kiểm tra tài nguyên còn lại trong Console và nhờ trợ giảng hướng dẫn nếu cần. Với AWS, xóa thêm [secret bạn đã tự tạo](aws/README.md#5-dọn-tài-nguyên) vì lệnh destroy không xóa nó.

**L3/L4 · Giai đoạn 2 · Track 2 · Bài cá nhân**

Mỗi học viên tự làm trọn lab trên tài khoản cloud của chính mình, tự trả chi phí phát sinh và nộp báo cáo riêng. Lớp không cấp sẵn secret: bạn tự tạo secret trong secret manager từ key LLM của mình. Trên AWS, chạy `create-secret` trước khi deploy. Trên Google Cloud, lượt deploy của bạn tạo secret trong Secret Manager.

Dùng chatbot có sẵn để build image, triển khai lên cloud và theo dõi một request thật từ API đến log. AWS là ví dụ chính. Google Cloud là lựa chọn thay thế.

## Mục tiêu học tập

| Làm được | Bằng chứng |
| --- | --- |
| Đưa image lên registry và chạy chatbot trên cloud | Image digest và kết quả deploy |
| Gọi API bằng một model tự chọn | Health check, release, provider, model và câu trả lời |
| Truy vết một request và thu hồi tài nguyên | Cùng `request_id` trong response và log, kết quả dọn lab |

## Đọc theo thứ tự

1. [SETUP.md](SETUP.md) để chọn provider LLM và chuẩn bị CLI. [PDF Console và xác thực CLI](output/pdf/day16-cloud-console-cli.pdf) có hướng dẫn theo màn hình.
2. [GUIDE.md](GUIDE.md) để deploy, kiểm tra API, đối chiếu log và dọn.
3. [CHECKLIST.md](CHECKLIST.md) để tự kiểm CP0–CP4.
4. [RUBRIC.md](RUBRIC.md), [SUBMISSION.md](SUBMISSION.md) và [mẫu báo cáo](REPORT_TEMPLATE.md) để chuẩn bị bài nộp.

## Bắt đầu nhanh

Ví dụ dùng AWS Terraform. Cấu hình `.env` và [đăng nhập AWS và đặt `LAB_NAME`](GUIDE.md#aws-identity-center) trước, sau đó chạy từ gốc repo trong cùng terminal.

```bash
export AWS_LLM_SECRET_ARN="$(./aws/lab.sh create-secret)"
./aws/lab.sh deploy-tf v1
./aws/lab.sh verify
./aws/lab.sh logs
```

Sau khi lưu kết quả verify và log, chạy lệnh thu hồi.

```bash
./aws/lab.sh destroy-tf
```

| Cloud | Triển khai bằng CLI | Triển khai bằng Terraform |
| --- | --- | --- |
| **AWS** | [ECR, ECS Fargate và CloudWatch](aws/README.md) | [Terraform AWS](aws/terraform/README.md) |
| **Google Cloud** | [Artifact Registry, Cloud Run và Cloud Logging](gcp/README.md) | [Terraform Google Cloud](gcp/terraform/README.md) |

## Cấu trúc repo

| Đường dẫn | Vai trò |
| --- | --- |
| `app/` | Chatbot, Dockerfile và lệnh kiểm chứng API |
| `aws/`, `gcp/` | Script triển khai, cấu hình cloud và hướng dẫn từng nhánh |
| `output/pdf/` | Hướng dẫn Console và xác thực CLI |
| `REPORT_TEMPLATE.md` | Mẫu để điền bằng chứng của lượt chạy |

Core được chấm trên một lượt chạy cloud theo [rubric 100 điểm](RUBRIC.md). L4 có thể thử phát hành và quay lui sau khi hoàn tất core.
