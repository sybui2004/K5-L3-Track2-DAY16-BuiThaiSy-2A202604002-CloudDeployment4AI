# Setup Day 16

> [!IMPORTANT]
> **Chuẩn bị luôn bước thu hồi tài nguyên.** Từ lúc deploy đến khi dọn xong, giữ cùng thư mục clone, `.states/`, `LAB_NAME`, Region và account hoặc project. Ghi lại [lệnh dọn đúng nhánh](README.md) để chạy sau khi lưu bằng chứng, kể cả nếu deploy lỗi hoặc dừng sớm.

Chạy lệnh từ thư mục gốc của lab. Cần Bash, Docker đang chạy với Buildx, Python 3.9+, curl và CLI của cloud đã chọn. Cài thêm Terraform 1.9+ và jq khi đi theo nhánh Terraform. Dùng tài khoản cloud của chính bạn và đặt `LAB_NAME` theo mã số học viên của bạn, ví dụ `day16-<MSSV>`. Tên bắt đầu bằng `day16-`, tối đa 30 ký tự thường, số hoặc dấu gạch ngang và kết thúc bằng chữ hoặc số. Dùng tên khác cho mỗi nhánh deploy.

## Tài khoản cloud của bạn

Lớp không cấp tài khoản cloud. Bạn dùng AWS account hoặc Google Cloud project của chính mình và tự trả chi phí phát sinh.

- Bật billing và đặt cảnh báo ngân sách trước khi deploy.
- AWS: đăng nhập bằng IAM user hoặc IAM Identity Center có đủ quyền tạo tài nguyên lab (account cá nhân có thể dùng `AdministratorAccess`). Không tạo access key cho root user.
- Google Cloud: dùng tài khoản có vai trò Owner trên project của bạn.

## Chọn provider và model

Nếu chưa có `.env`, sao chép `.env.example` thành `.env`. Điền ba biến sau.

```dotenv
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.1-flash-lite
LLM_API_KEY=
```

Điền key API của provider đã chọn vào `LLM_API_KEY`. Model cần hỗ trợ tool calling và được tài khoản API của bạn cấp quyền sử dụng. Các ID sau là ví dụ và cũng là mặc định nếu để trống `LLM_MODEL`.

| `LLM_PROVIDER` | Ví dụ `LLM_MODEL` | Key cần dùng |
| --- | --- | --- |
| `openai` | `gpt-4.1-mini` | OpenAI Platform |
| `gemini` | `gemini-3.1-flash-lite` | Google AI Studio / Gemini API |
| `claude` | `claude-haiku-5-5` | Anthropic Claude API |
| `deepseek` | `deepseek-flash` | DeepSeek API |
| `openrouter` | `openai/gpt-4.1-mini` | OpenRouter, dùng được cho lượt test |

Kiểm tra lựa chọn và sự có mặt của key mà không đưa giá trị key ra terminal.

```bash
python3 app/read_key.py .env --settings
python3 app/read_key.py .env >/dev/null && printf 'LLM key configured\n'
```

Giữ `.env` trên máy cá nhân. Lớp không cấp secret: key được lưu vào secret manager của chính bạn ([AWS](aws/README.md#3-tự-tạo-secret-rồi-triển-khai) tạo bằng `create-secret`, Google Cloud tạo khi deploy) và vào container dưới tên `LLM_API_KEY`. Các biến shell cùng tên ghi đè cấu hình trong `.env`. Khi nâng cấp một lab đã có tag image từ bản trước, deploy bằng tag mới để build image hỗ trợ các biến này.

## Đăng nhập cloud

AWS CLI hoặc gcloud vẫn cần cho nhánh Terraform. Làm theo [cách kết nối Terraform với phiên cloud](GUIDE.md#kết-nối-terraform-với-aws-hoặc-google-cloud) để kiểm tra danh tính trước khi chạy script.

Nếu chọn triển khai bằng CLI, theo các bước lấy quyền và đặt biến của cloud tương ứng. [AWS CLI](aws/README.md) · [Google Cloud CLI](gcp/README.md)

[Hướng dẫn Console và xác thực CLI có ảnh](output/pdf/day16-cloud-console-cli.pdf)

Tài liệu model [OpenAI](https://platform.openai.com/docs/models/gpt-4.1-mini) · [Gemini](https://ai.google.dev/gemini-api/docs/models) · [Claude](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions) · [DeepSeek](https://api-docs.deepseek.com/guides/tool_calls/) · [OpenRouter](https://openrouter.ai/models).
