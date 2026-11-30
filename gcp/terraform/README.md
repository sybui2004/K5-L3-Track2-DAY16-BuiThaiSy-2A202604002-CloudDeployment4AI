# Terraform Google Cloud · Cloud Run

> [!IMPORTANT]
> **Sau khi lưu bằng chứng, chạy `./gcp/lab.sh destroy-tf` từ gốc repo**, kể cả nếu deploy lỗi hoặc dừng sớm. Script gọi `terraform destroy` với state của lab. Giữ cùng checkout, `.states/`, project, Region và `LAB_NAME` cho đến khi thấy `cleanup_ok lab=...`.

Chuẩn bị project của bạn đã bật billing, Docker, Terraform, jq và `LLM_API_KEY` theo hướng dẫn setup. [SETUP.md](../../SETUP.md)

## Chạy trọn lab

Đăng nhập bằng gcloud, xác minh đúng tài khoản và đặt `GCP_PROJECT`, `GCP_REGION`, `LAB_NAME` theo guide. Script tự chuyển access token của phiên đang active cho Terraform. Sau đó chạy từ gốc repo, trong cùng terminal. [Kết nối Terraform với Google Cloud](../../GUIDE.md#google-cloud)

```bash
./gcp/lab.sh deploy-tf v1
./gcp/lab.sh verify
./gcp/lab.sh logs
```

Lưu kết quả kiểm tra và log, rồi thu hồi tài nguyên.

```bash
./gcp/lab.sh destroy-tf
```

`deploy-tf` dùng phiên gcloud đang hoạt động để chạy Terraform. Script tạo Artifact Registry, service account và Secret Manager, build và push image, thêm key từ `.env` rồi triển khai Cloud Run bằng digest của image.

Project cần bật các API sau. Chạy một lần trước khi deploy; các API vẫn được bật sau khi dọn lab.

```bash
gcloud services enable artifactregistry.googleapis.com run.googleapis.com iam.googleapis.com secretmanager.googleapis.com --project "$GCP_PROJECT"
```

`verify` gọi trực tiếp `/ready`, `/version` và `/chat` bằng ID token của phiên gcloud. Người gọi cần quyền Cloud Run Invoker trên service. Dùng `request_id` để tìm dòng `chat_ok` trước khi dọn lab.

## Xem Terraform và cấu hình nâng cao

- [Cấu hình hạ tầng](main.tf) mô tả image, startup probe, runtime service account và IAM trên secret. State lưu thông tin tham chiếu tới secret version. Giá trị key được ghi vào Secret Manager qua gcloud.
- Nếu cần cấp quyền cho một caller cụ thể, đặt `TF_VAR_invoker_member=user:EMAIL_HOC_VIEN` trước khi deploy. Mỗi lượt deploy đọc key hiện tại để thêm secret version. Khi muốn dùng lại một version, đặt `GCP_SECRET_VERSION`.
- Dùng `./gcp/lab.sh deploy-tf v2` cho bản mới, rồi `./gcp/lab.sh deploy-tf v1` để trở về digest v1. Artifact Registry dùng tag bất biến.
- Giữ state trong thư mục `gcp/terraform/.states/` đến khi dọn tài nguyên xong. Dùng tên lab khác nếu chọn thêm luồng gcloud.

Tham khảo [Terraform Cloud Run service](https://registry.terraform.io/providers/hashicorp/google/latest/docs/resources/cloud_run_v2_service) và [xác thực request Cloud Run](https://docs.cloud.google.com/run/docs/authenticating/developers).
