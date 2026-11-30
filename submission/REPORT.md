# Báo cáo Day 16 · Triển khai chatbot trên cloud

## Lượt chạy

| Trường | Giá trị |
| --- | --- |
| Cloud và cách triển khai | AWS · Terraform (`./aws/lab.sh deploy-tf`) · ECS Fargate |
| Tên lab và Region | `day16-lab-tf` · `ap-southeast-1` |
| Release, provider và model | `v1` · `deepseek` · `deepseek-flash` |
| Image digest | `sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7` |

## Deploy và kiểm chứng API

Dòng xác nhận deploy:

```text
Deployed v1 (sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7). Run aws/lab.sh endpoint to get the task URL.
```

Kết quả `./aws/lab.sh verify`:

```text
DAY16_SMOKE {"status": "ok", "version": "v1", "model": "deepseek-flash", "provider": "deepseek", "request_id": "a888603feaaa400caf1d0079588d556b", "reply": "Theo ghi chú Day 16, quy trình gồm 3 bước chính (chọn theo cloud):\n\n**AWS**\n1. Đẩy Docker image lên **ECR** (lưu trữ image).\n2. Triển khai service trên **ECS** với **Fargate** làm phần compute.\n3. Gửi log về **CloudWatch** để theo dõi.\n\n**Google Cloud**\n1. Đẩy image lên **Artifact Registry**.\n2. Chạy container bằng **Cloud Run**.\n3. Gửi log về **Cloud Logging**.\n\nNếu bạn cần chi tiết phần quản lý secrets (API key, token cho chatbot), cho mình biết nhé."}
```

## Đối chiếu log

Dòng `chat_ok` trong CloudWatch Logs (`/ecs/day16-lab-tf`) có cùng `request_id` với `DAY16_SMOKE`:

```text
2026-11-30T09:24:52.883000+00:00 ecs/chatbot/38bad7aea16f4bcf9c806360cac29928 INFO:     chat_ok request_id=a888603feaaa400caf1d0079588d556b version=v1 latency_ms=3178 tool_calls=2
```

Release: `v1` · `tool_calls`: `2` · `latency_ms`: `3178` · `request_id` `a888603feaaa400caf1d0079588d556b` khớp với kết quả `DAY16_SMOKE` ở trên.

## Danh tính, đường request và secret

- **Danh tính deploy:** IAM user của học viên (profile AWS CLI `day16-sandbox`) chạy `lab.sh` và Terraform trên máy local. Danh tính này tạo VPC, security group, ECR, ECS cluster/service, IAM execution role, CloudWatch log group, ghi SSM parameter và push image lên ECR. Nó chỉ dùng lúc triển khai và không gắn vào container.
- **Danh tính runtime:** ECS task chạy bằng IAM role `day16-lab-tf-execution`. Role này chỉ tin `ecs-tasks.amazonaws.com` trong đúng account (điều kiện `aws:SourceAccount`). Quyền gồm: kéo image từ đúng ECR repo của lab (`ecr:GetAuthorizationToken` phải dùng `Resource: *` vì action này không hỗ trợ giới hạn theo resource), ghi log vào log group `/ecs/day16-lab-tf`, và `ssm:GetParameters` trên đúng ARN của parameter chứa key. Container không có task role, vì code chatbot không gọi AWS API mà chỉ gọi provider LLM.
- **Secret:** key LLM nằm trong `.env` trên máy học viên, không có trong image và không có trong Git. `lab.sh` đưa key lên SSM Parameter Store dạng `SecureString` tại `/day16/terraform/day16-lab-tf/<lineage>/llm-api-key/deepseek`. Task definition tham chiếu ARN đó trong mục `secrets`, nên ECS agent đọc key bằng execution role và inject vào container dưới tên biến `LLM_API_KEY` lúc khởi động. Giá trị key không xuất hiện trong Terraform variables hay task definition.
- **Đường request:** máy học viên → public IPv4 của Fargate task, cổng TCP 8080 → container FastAPI. Security group chỉ cho vào TCP 8080 từ IPv4 `/32` của học viên (`STUDENT_CIDR`), còn chiều ra chỉ mở HTTPS 443. Task nằm trong public subnet có route tới Internet Gateway và gọi `https://api.deepseek.com` để lấy phản hồi LLM. Log stdout/stderr đi qua driver `awslogs` vào CloudWatch.

## Dọn tài nguyên

Lệnh: `./aws/lab.sh destroy-tf` (cùng checkout, `LAB_NAME=day16-lab-tf`, `AWS_REGION=ap-southeast-1`, cùng account).

```text
Destroy complete! Resources: 18 destroyed.
cleanup_ok lab=day16-lab-tf
```

## Phần tự chọn hoặc lỗi còn gặp

- Lỗi đã gặp và xử lý: lần test local đầu tiên trả 502 với `error_type=OpenAIInvalidRequestError`, do `LLM_MODEL=deepseek/deepseek-v4-flash` (ID kiểu OpenRouter). Liệt kê `GET https://api.deepseek.com/models` thì thấy ID hợp lệ là `deepseek-flash`. Sau khi sửa `.env`, smoke test local trả `status: ok` và log `chat_ok ... tool_calls=2`.
- L4 `v1 → v2 → v1`: đã thực hiện bằng `./aws/lab.sh deploy-tf v2`, `verify`, rồi `./aws/lab.sh deploy-tf v1`, `verify`.

  | Bước | Task definition | `DAY16_SMOKE` |
  | --- | --- | --- |
  | Deploy `v1` | revision 1 | `status: ok`, `version: v1`, `request_id: a888603feaaa400caf1d0079588d556b` |
  | Phát hành `v2` | revision 2 | `status: ok`, `version: v2`, `request_id: 9b4cf095310d4c15adf61514277cfbe9` |
  | Quay lui `v1` | revision 3 | `status: ok`, `version: v1`, `request_id: 529c587a532e433b984bf8c03ec5a1fd` |

  Mỗi lần đổi release, Terraform tạo task definition mới (đổi `APP_VERSION`) và cập nhật ECS service tại chỗ (`1 added, 1 changed, 1 destroyed`). ECS thay task cũ bằng task mới rồi mới báo xong. Mã nguồn không đổi giữa hai release nên tag `v1` và `v2` cùng trỏ tới một image digest `sha256:043e6a85650570fe6551c996b69d1e3ebf1425b815133f598e88b4939784ddf7`. ECR dùng tag bất biến, và task definition luôn ghim theo digest.
