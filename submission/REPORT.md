# Báo cáo Day 16 · Triển khai chatbot trên cloud

## Lượt chạy

| Trường | Giá trị |
| --- | --- |
| Họ tên và MSSV | `Bùi Thái Sỹ` · `2A202604002` |
| Cloud và cách triển khai | AWS (account cá nhân) · Terraform (`./aws/lab.sh deploy-tf`) · ECS Fargate |
| Tên lab và Region | `day16-2a202604002-tf` · `ap-southeast-1` |
| Release, provider và model | `v1` · `deepseek` · `deepseek-flash` |
| Image digest | `sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7` |

## Deploy và kiểm chứng API

Tự tạo secret chứa key LLM trong AWS Secrets Manager trước khi deploy (`export AWS_LLM_SECRET_ARN="$(./aws/lab.sh create-secret)"`):

```text
arn:aws:secretsmanager:ap-southeast-1:278029335082:secret:day16/day16-2a202604002-tf/llm-api-key/deepseek-e1WOeN
```

Dòng xác nhận deploy:

```text
task_definition = "arn:aws:ecs:ap-southeast-1:278029335082:task-definition/day16-2a202604002-tf:1"
Deployed v1 (sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7). Run aws/lab.sh endpoint to get the task URL.
```

Kết quả `./aws/lab.sh verify`:

```text
DAY16_SMOKE {"status": "ok", "version": "v1", "model": "deepseek-flash", "provider": "deepseek", "request_id": "7cd751a5f65047499f5928d0f510b375", "reply": "Theo ghi chú Day 16, các bước triển khai chatbot trên cloud:\n\n**AWS**\n1. Build Docker image của chatbot.\n2. Push image lên **ECR** (nơi lưu image).\n3. Tạo service trên **ECS** (điều phối service).\n4. Dùng **Fargate** làm compute chạy container.\n5. Gửi log về **CloudWatch**.\n\n**Google Cloud**\n1. Build Docker image của chatbot.\n2. Push image lên **Artifact Registry**.\n3. Deploy container lên **Cloud Run** (Cloud Run phục vụ container).\n4. Gửi log về **Cloud Logging**.\n\nĐiểm chung: image → registry → dịch vụ chạy container → logging. Bạn muốn mình đi sâu vào phần secrets (API key, biến môi trường) không?"}
```

## Đối chiếu log

Dòng `chat_ok` trong CloudWatch Logs (`/ecs/day16-2a202604002-tf`, lấy bằng `./aws/lab.sh logs`) có cùng `request_id` với `DAY16_SMOKE`:

```text
2026-11-30T09:50:36.977000+00:00 ecs/chatbot/2715ef73f8b3403a8e48b55331ba422c INFO:     chat_ok request_id=7cd751a5f65047499f5928d0f510b375 version=v1 latency_ms=2695 tool_calls=2
```

Release: `v1` · `tool_calls`: `2` · `latency_ms`: `2695` · `request_id` `7cd751a5f65047499f5928d0f510b375` khớp với kết quả `DAY16_SMOKE` ở trên.

## Danh tính, đường request và secret

- **Danh tính deploy:** IAM user `AdminUser` trong AWS account cá nhân của học viên (profile AWS CLI `day16-sandbox`), không phải root user. Danh tính này chạy `lab.sh` và Terraform trên máy local, tạo secret trong Secrets Manager, VPC, security group, ECR, ECS cluster/service, IAM execution role và CloudWatch log group, rồi push image lên ECR. Nó chỉ dùng lúc triển khai và không gắn vào container.
- **Danh tính runtime:** ECS task chạy bằng IAM role `day16-2a202604002-tf-execution`. Role này chỉ tin `ecs-tasks.amazonaws.com` trong đúng account (điều kiện `aws:SourceAccount`). Quyền gồm: kéo image từ đúng ECR repo của lab (`ecr:GetAuthorizationToken` phải dùng `Resource: *` vì action này không hỗ trợ giới hạn theo resource), ghi log vào log group `/ecs/day16-2a202604002-tf`, và `secretsmanager:GetSecretValue` trên đúng ARN của secret học viên tự tạo. Container không có task role, vì code chatbot không gọi AWS API mà chỉ gọi provider LLM.
- **Secret:** key LLM nằm trong `.env` trên máy học viên, không có trong image và không có trong Git. Học viên tự tạo secret `day16/day16-2a202604002-tf/llm-api-key/deepseek` trong AWS Secrets Manager bằng `./aws/lab.sh create-secret`. Lệnh này chỉ in ARN, không in giá trị key. Terraform chỉ nhận ARN qua `AWS_LLM_SECRET_ARN`. Task definition tham chiếu ARN đó trong mục `secrets` (`valueFrom = "arn:aws:secretsmanager:ap-southeast-1:278029335082:secret:day16/day16-2a202604002-tf/llm-api-key/deepseek-e1WOeN"`), nên ECS agent đọc key bằng execution role và inject vào container dưới tên biến `LLM_API_KEY` lúc khởi động. Giá trị key không xuất hiện trong Terraform state, Terraform variables hay task definition. Secret nằm ngoài Terraform nên `destroy-tf` không xóa nó, phải xóa riêng (xem phần dọn tài nguyên).
- **Đường request:** máy học viên → public IPv4 của Fargate task, cổng TCP 8080 → container FastAPI. Security group chỉ cho vào TCP 8080 từ IPv4 `/32` của học viên, còn chiều ra chỉ mở HTTPS 443. Task nằm trong public subnet có route tới Internet Gateway và gọi `https://api.deepseek.com` để lấy phản hồi LLM. Log stdout/stderr đi qua driver `awslogs` vào CloudWatch.

## Dọn tài nguyên

Lệnh: `./aws/lab.sh destroy-tf` (cùng checkout, `LAB_NAME=day16-2a202604002-tf`, `AWS_REGION=ap-southeast-1`, cùng account).

```text
Destroy complete! Resources: 18 destroyed.
cleanup_ok lab=day16-2a202604002-tf
```

Xóa secret tự tạo: `aws secretsmanager delete-secret --region "$AWS_REGION" --secret-id "$AWS_LLM_SECRET_ARN"`

```json
{
    "ARN": "arn:aws:secretsmanager:ap-southeast-1:278029335082:secret:day16/day16-2a202604002-tf/llm-api-key/deepseek-e1WOeN",
    "Name": "day16/day16-2a202604002-tf/llm-api-key/deepseek",
    "DeletionDate": "2026-12-30T09:57:21.221000+00:00"
}
```

Xóa access key: sau khi dọn xong, vào IAM → Users → `AdminUser` → Security credentials, chọn access key đã dùng cho profile `day16-sandbox` → Deactivate → Delete. User không còn access key đang hoạt động.

Kiểm tra sau khi dọn: ECS cluster `day16-2a202604002-tf` ở trạng thái `INACTIVE`, không còn task definition `ACTIVE`, VPC hay ECR repository của lab trong Region.

Log đầy đủ của lượt chạy này nằm trong [`evidence/v2/`](evidence/v2/); log lượt chạy cũ `day16-lab-tf` nằm trong [`evidence/`](evidence/).

## Phần tự chọn hoặc lỗi còn gặp

- Lỗi đã gặp và xử lý: lần test local đầu tiên trả 502 với `error_type=OpenAIInvalidRequestError`, do `LLM_MODEL=deepseek/deepseek-v4-flash` (ID kiểu OpenRouter). Liệt kê `GET https://api.deepseek.com/models` thì thấy ID hợp lệ là `deepseek-flash`. Sau khi sửa `.env`, smoke test local trả `status: ok` và log `chat_ok ... tool_calls=2`.
- Đã chạy lại lab theo bản cập nhật của đề (secret tự tạo trong Secrets Manager thay cho SSM parameter tự động). Toàn bộ bằng chứng trong báo cáo thuộc lượt chạy mới `day16-2a202604002-tf`. Lượt chạy cũ `day16-lab-tf` cũng đã được dọn (`cleanup_ok lab=day16-lab-tf`).
- L4 `v1 → v2 → v1`: đã thực hiện bằng `./aws/lab.sh deploy-tf v2`, `verify`, rồi `./aws/lab.sh deploy-tf v1`, `verify`.

  | Bước | Task definition | `DAY16_SMOKE` |
  | --- | --- | --- |
  | Deploy `v1` | revision 1 | `status: ok`, `version: v1`, `request_id: 7cd751a5f65047499f5928d0f510b375` |
  | Phát hành `v2` | revision 2 | `status: ok`, `version: v2`, `request_id: c43c8cfccd1244428518f54178aea6b3` |
  | Quay lui `v1` | revision 3 | `status: ok`, `version: v1`, `request_id: d2c2f3da8a734dfd95a906ae8ec7bbe3` |

  Mỗi lần đổi release, Terraform tạo task definition mới (đổi `APP_VERSION`) và cập nhật ECS service tại chỗ (`1 added, 1 changed, 1 destroyed`). ECS thay task cũ bằng task mới rồi mới báo xong. Mã nguồn không đổi giữa hai release nên tag `v1` và `v2` cùng trỏ tới một image digest `sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7`. ECR dùng tag bất biến, và task definition luôn ghim theo digest.
