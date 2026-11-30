# Hướng dẫn AWS · ECS trên Fargate

> [!IMPORTANT]
> **Sau khi lưu bằng chứng, chạy `./aws/lab.sh destroy` từ gốc repo**, kể cả nếu deploy lỗi hoặc dừng sớm. Giữ cùng checkout, AWS account, Region và `LAB_NAME`, rồi kiểm tra dòng `cleanup_ok lab=...`. Sau đó xóa secret bạn đã tự tạo theo [bước dọn tài nguyên](#5-dọn-tài-nguyên).

[Hướng dẫn Console và xác thực CLI](../output/pdf/day16-cloud-console-cli.pdf) · [Nhánh Terraform tự chọn](terraform/README.md)

Docker image đi vào ECR. ECS chạy một task Fargate trong VPC của lab. Task gửi log sang CloudWatch và gọi provider LLM bằng HTTPS. AWS CloudFormation định nghĩa hạ tầng, còn `aws/lab.sh` điều khiển triển khai bằng AWS CLI.

## 1. Kiểm tra danh tính và phạm vi lab

Dùng AWS account của chính bạn, đăng nhập theo [hướng dẫn xác thực](../GUIDE.md#aws-identity-center). Chọn Region và tên lab. Thay `<MSSV>` bằng mã số học viên, viết thường.

```bash
export AWS_PROFILE=day16  # Bỏ dòng này nếu dùng credential mặc định.
export AWS_REGION=us-east-1
aws sts get-caller-identity

export LAB_NAME="day16-<MSSV>"
export STUDENT_CIDR="$(curl -4fsS https://checkip.amazonaws.com)/32"
```

Danh tính triển khai cần quyền CloudFormation và quyền tạo các tài nguyên trong template, gồm IAM execution role. Đọc template để biết lab sẽ tạo gì trong account của bạn.

## 2. Đọc IAM và đường mạng

Mở [infra.yaml](infra.yaml) và xác định các phần sau.

- **IAM.** Task execution role chỉ kéo image từ ECR repo của stack, ghi vào log streams của stack và đọc đúng ARN chứa key. `ecr:GetAuthorizationToken` dùng `Resource: '*'` vì action đó không hỗ trợ resource scope. Mã chatbot chỉ gọi provider LLM nên container không cần ECS task role.
- **VPC.** Hai subnet nằm ở hai Availability Zone. Route table có đường đến Internet Gateway. ECS gắn public IPv4 cho task để kéo image và gọi provider LLM. Security group chỉ nhận TCP 8080 từ IPv4 `/32` của học viên, và cho phép HTTPS outbound.
- **ECS.** Service giữ một task Fargate. Container health check gọi `/healthz`. Task definition trỏ đến một ECR image digest và gửi stdout/stderr qua driver `awslogs`.

Endpoint HTTP của lab giới hạn theo IP và chỉ dùng dữ liệu mẫu. Khi task được thay thế, lấy URL mới bằng lệnh `endpoint`.

## 3. Tự tạo secret, rồi triển khai

Lớp không cấp sẵn secret. Mỗi học viên tự tạo một AWS Secrets Manager secret chứa key LLM của mình, trong cùng account và Region với lab. Điền `LLM_API_KEY` trong `.env`, rồi chạy từ thư mục gốc của repo:

```bash
export AWS_LLM_SECRET_ARN="$(./aws/lab.sh create-secret)"
echo "$AWS_LLM_SECRET_ARN"
```

Secret có tên `day16/$LAB_NAME/llm-api-key/<provider>`. Lệnh chỉ in ARN, không in giá trị key. Bước này chạy một lần và áp dụng cho cả nhánh CLI lẫn Terraform. `deploy` và `deploy-tf` dừng lại nếu thiếu ARN. Khi mở terminal mới, lấy lại ARN (thay `<provider>` bằng giá trị `LLM_PROVIDER`):

```bash
export AWS_LLM_SECRET_ARN="$(aws secretsmanager describe-secret --region "$AWS_REGION" --secret-id "day16/$LAB_NAME/llm-api-key/<provider>" --query ARN --output text)"
```

Sau đó triển khai:

```bash
./aws/lab.sh deploy v1
./aws/lab.sh verify
./aws/lab.sh logs
```

Có thể gọi từng API thủ công để quan sát request và response.

```bash
BASE_URL="$(./aws/lab.sh endpoint)"
curl -fsS "$BASE_URL/healthz"
curl -fsS "$BASE_URL/version"
curl -fsS "$BASE_URL/chat" -H 'Content-Type: application/json' \
  --data '{"message":"Theo Day 16, vai trò của Fargate là gì?"}'
```

Lần chạy đầu tạo VPC, IAM, ECR, ECS cluster và CloudWatch log group. Script sau đó push image, đọc digest từ ECR và cập nhật stack với task definition và service. ECR dùng tag bất biến. Dùng release mới khi thay đổi code. Triển khai `v2` rồi chạy lại `deploy v1` để chuyển service về image digest của bản đầu và gọi lại `/version`.

Ở thời điểm khởi động, ECS đọc secret theo ARN và inject key qua trường `Secrets` của task definition. Execution role chỉ được đọc đúng ARN đó.

## 4. Đổi key hoặc dùng KMS riêng

Khi đổi key, cập nhật giá trị secret trong Secrets Manager rồi khởi động task mới để ECS đọc phiên bản mới. Nếu bạn mã hóa secret bằng khóa KMS tự quản lý, cấp thêm `kms:Decrypt` trên đúng khóa cho execution role trước khi deploy.

## 5. Dọn tài nguyên

```bash
./aws/lab.sh destroy
```

Lệnh chờ xóa stack, gồm ECS, ECR images, log group và VPC, nhưng không xóa secret bạn tự tạo. Lên lịch xóa đúng secret đó và lưu đầu ra có `DeletionDate` làm bằng chứng:

```bash
aws secretsmanager delete-secret --region "$AWS_REGION" --secret-id "$AWS_LLM_SECRET_ARN"
```

Secret chờ xóa vẫn giữ tên. Nếu cần chạy lại lab với cùng tên trong thời gian này, dùng `aws secretsmanager restore-secret` với cùng `--region` và `--secret-id`, hoặc chọn `LAB_NAME` khác.

Fargate, public IPv4, ECR, CloudWatch và provider LLM có thể phát sinh chi phí trong quá trình chạy bài.

Tài liệu [AWS CLI và Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ECS_AWSCLI_Fargate.html) · [ECS task execution role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html) · [Inject secret từ Secrets Manager](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html)
