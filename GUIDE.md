# Hướng dẫn thực hành Day 16

> [!IMPORTANT]
> **Dọn tài nguyên ngay sau khi lưu bằng chứng, kể cả khi deploy lỗi hoặc dừng giữa chừng.** Dùng lệnh đúng nhánh trong bảng CP0, từ cùng thư mục clone và với cùng `LAB_NAME`, Region, account hoặc project. Giữ `.states/` cho đến khi thấy `cleanup_ok lab=...`.

Đi theo CP0–CP4 và giữ bằng chứng của cùng một lượt chạy. Dùng [checklist](CHECKLIST.md) để biết khi nào có thể chuyển bước.

## CP0 · Chuẩn bị một lượt chạy

1. Hoàn tất [SETUP.md](SETUP.md), bao gồm key của provider đã chọn và phiên đăng nhập tài khoản cloud của bạn.
2. Chọn một cloud và một cách triển khai. Nếu dùng Terraform, [kết nối với cloud đã chọn](#kết-nối-terraform-với-aws-hoặc-google-cloud) ở dưới. Nếu triển khai bằng CLI, đặt biến theo [hướng dẫn AWS](aws/README.md) hoặc [hướng dẫn Google Cloud](gcp/README.md).
3. Dùng cặp lệnh trên đúng một hàng để triển khai và thu hồi. Giữ nguyên tên lab, account hoặc project, Region và thư mục clone trong suốt lượt chạy.

| Cloud | Cách triển khai | Lệnh deploy | Lệnh thu hồi |
| --- | --- | --- | --- |
| AWS | Terraform | `./aws/lab.sh deploy-tf v1` | `./aws/lab.sh destroy-tf` |
| AWS | CLI | `./aws/lab.sh deploy v1` | `./aws/lab.sh destroy` |
| Google Cloud | Terraform | `./gcp/lab.sh deploy-tf v1` | `./gcp/lab.sh destroy-tf` |
| Google Cloud | CLI | `./gcp/lab.sh deploy v1` | `./gcp/lab.sh destroy` |

### Kết nối Terraform với AWS hoặc Google Cloud

Terraform quản lý hạ tầng qua provider đã cấu hình trong repo. Với nhánh Terraform của bài này, giữ CLI của cloud đã chọn vì `lab.sh` dùng CLI để xác thực hoặc xác định danh tính, đăng nhập registry, cập nhật giá trị secret và xem log. Học viên chạy `deploy-tf`, `verify`, `logs` và `destroy-tf` bằng script, trong cùng terminal.

Cài Terraform 1.9 trở lên và jq, sau đó kiểm tra hai lệnh sau. Thay `<MSSV>` bằng mã số học viên viết thường, và các giá trị account hoặc project trong ví dụ dưới đây bằng thông tin tài khoản của bạn. [Cài Terraform](https://developer.hashicorp.com/terraform/install)

```bash
terraform version
jq --version
```

#### AWS Identity Center

Dùng AWS account của chính bạn và đăng nhập bằng IAM user hoặc IAM Identity Center do bạn tạo, không tạo access key cho root user. Với IAM user, chạy `aws configure --profile day16` một lần. Với Identity Center, chạy `aws configure sso --profile day16` một lần, rồi `aws sso login --profile day16` mỗi khi phiên hết hạn. [Cấu hình AWS CLI qua IAM Identity Center](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)

```bash
export AWS_PROFILE=day16
export AWS_REGION=us-east-1
export LAB_NAME="day16-<MSSV>-tf"
aws sts get-caller-identity
```

So khớp `Account` và danh tính trong `Arn` với tài khoản của bạn. AWS CLI và Terraform AWS provider cùng đọc profile qua `AWS_PROFILE`. Khi chuyển sang SSO, dùng terminal mới để tránh các biến credential của phiên cũ ghi đè profile. [Xác thực AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs#authentication-and-configuration)

Giữ credential trong profile hoặc terminal, và chỉ điền key của model vào `.env`. [Hướng dẫn CLI có ảnh](output/pdf/day16-cloud-console-cli.pdf)

#### Google Cloud

Đăng nhập bằng tài khoản Google của bạn và dùng project của chính bạn, đã bật billing. Dùng `GCP_PROJECT` để chọn đích triển khai và đối chiếu tài khoản đang active trước khi chạy Terraform.

```bash
gcloud auth login
export GCP_PROJECT=PROJECT_ID_CUA_BAN
export GCP_REGION=us-central1
export LAB_NAME="day16-<MSSV>-tf"
gcloud auth list --filter=status:ACTIVE --format='value(account)'
gcloud projects describe "$GCP_PROJECT" --format='value(projectId)'
```

Trong luồng lab, `gcloud auth login` là đủ. Khi chạy `deploy-tf` hoặc `destroy-tf`, script lấy access token tạm thời từ phiên gcloud đang active và truyền vào Google provider qua `GOOGLE_OAUTH_ACCESS_TOKEN`. Terraform nhận project và Region từ `GCP_PROJECT` và `GCP_REGION`. Nếu phiên hết hạn, đăng nhập lại bằng cùng tài khoản rồi chạy lại lệnh của lab. [Access token của gcloud](https://docs.cloud.google.com/sdk/gcloud/reference/auth/print-access-token) · [Xác thực Google provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs/guides/provider_reference#authentication-configuration)

Sau khi kiểm tra danh tính, tiếp tục với [Terraform AWS](aws/terraform/README.md) hoặc [Terraform Google Cloud](gcp/terraform/README.md). `deploy-tf` tự chạy `terraform init` và `terraform apply`. `destroy-tf` dùng state của lượt deploy để thu hồi hạ tầng.

### Chạy local nếu muốn thử key trước

```bash
docker buildx build --load -t day16-chatbot:local app
(
  read -r LLM_PROVIDER LLM_MODEL < <(python3 app/read_key.py .env --settings)
  export LLM_PROVIDER LLM_MODEL
  LLM_API_KEY="$(python3 app/read_key.py .env)" docker run --rm \
    -p 127.0.0.1:8080:8080 --env LLM_PROVIDER --env LLM_MODEL --env LLM_API_KEY day16-chatbot:local
)
```

Trong terminal khác, chạy `DAY16_SERVICE_URL=http://127.0.0.1:8080 python3 app/smoke.py`. Dừng container local trước khi dùng Cloud Run Proxy ở cổng 8080.

## CP1 · Deploy image lên cloud

Nếu dùng AWS, [tự tạo secret](aws/README.md#3-tự-tạo-secret-rồi-triển-khai) trước khi deploy:

```bash
export AWS_LLM_SECRET_ARN="$(./aws/lab.sh create-secret)"
```

Nếu dùng Google Cloud, lệnh deploy tạo secret trong Secret Manager của project từ key trong `.env`.

Chạy lệnh deploy ở bảng CP0. Script build và push image, cấu hình key runtime và đợi dịch vụ triển khai. Giữ dòng `Deployed` gồm release và image digest. GCP CLI có thể xem digest bằng lệnh dưới nếu đầu ra deploy chỉ hiện URL.

```bash
IMAGE="${GCP_REGION:-us-central1}-docker.pkg.dev/$GCP_PROJECT/$LAB_NAME/chatbot:v1"
gcloud artifacts docker images describe "$IMAGE" --project "$GCP_PROJECT" \
  --format='value(image_summary.digest)'
```

## CP2 · Gọi API cloud

Chạy `verify` bằng script của nhánh. Ví dụ AWS.

```bash
./aws/lab.sh verify
```

`verify` gọi health check, `/version` và `/chat`. Health path là `/healthz` trên AWS và `/ready` trên Cloud Run. Giữ dòng `DAY16_SMOKE` có `status`, `version`, `provider`, `model`, `reply` và `request_id`.

## CP3 · Đối chiếu log và quyền

Chạy `logs` bằng script của nhánh rồi tìm `chat_ok` với đúng `request_id` và release vừa ghi. Giữ dòng đó để tra `latency_ms` và `tool_calls`.

Mô tả ngắn trong báo cáo danh tính triển khai, danh tính runtime, nơi key được lưu và đường request đi từ máy gọi đến container. Xem [AWS IAM và mạng](aws/README.md#2-đọc-iam-và-đường-mạng) hoặc [hướng dẫn Google Cloud](gcp/README.md).

## CP4 · Dọn tài nguyên

Giữ kết quả và log trước khi chạy đúng lệnh dọn trong bảng CP0. Lưu dòng `cleanup_ok lab=...` làm bằng chứng. Nếu chưa thấy dòng này, kiểm tra lỗi và tài nguyên còn lại trong Console trước khi nộp bài.

```bash
./aws/lab.sh destroy-tf
```

Ví dụ trên dành cho AWS Terraform. Script in `cleanup_ok` sau khi dọn thành công. Giữ thư mục `.states/` trong checkout đến khi đã xác minh cleanup. Nếu báo thiếu state, sai chủ sở hữu hoặc thiếu quyền thì kiểm tra lại checkout, danh tính và các biến cloud trước khi thử lại. Với AWS, xóa thêm [secret bạn đã tự tạo](aws/README.md#5-dọn-tài-nguyên) vì lệnh destroy không xóa nó.

## L4 · Thử phát hành và quay lui (tự chọn)

Trước CP4, deploy thêm `v2`, gọi `verify`, rồi deploy lại `v1` và kiểm tra trường `version`. Sau khi thu đủ bằng chứng, dọn theo cùng phương thức deploy.

## Khi chạy lỗi

| Tín hiệu | Kiểm tra |
| --- | --- |
| Lỗi đăng nhập hoặc thiếu quyền | Account/project đang active, Region và quyền của tài khoản theo [SETUP.md](SETUP.md) |
| Build hoặc push thất bại | Docker đang chạy, tên lab và registry đúng, tag mới khi build nội dung khác |
| `verify` trả 502 | Key khớp provider, model có quyền truy cập và hỗ trợ tool calling. Đọc log của lượt gọi |
| Gọi Cloud Run bị từ chối | Phiên gcloud active có quyền Cloud Run Invoker và đang dùng `/ready` cho health |
| Gọi ECS bị timeout | Task đang healthy và IPv4 hiện tại nằm trong rule `STUDENT_CIDR` |
