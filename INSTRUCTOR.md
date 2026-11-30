# Chuẩn bị lớp Day 16

1. Lab làm cá nhân. Mỗi học viên dùng AWS account hoặc Google Cloud project của chính mình và tự trả chi phí. Lớp không cấp tài khoản, quyền hay secret.
2. Báo trước cho học viên: cần bật billing, chuẩn bị key LLM, và bắt buộc thu hồi tài nguyên cùng secret sau lab. Xem [SETUP.md](SETUP.md).
3. Trước buổi lab, clone mới và dùng một tài khoản cá nhân để chạy `create-secret` (AWS), `deploy`, `verify`, `logs` và `destroy` hoặc cặp Terraform tương ứng. Xác nhận smoke test, `chat_ok`, `cleanup_ok` và xóa được secret đã tạo.
4. Khi học viên báo thiếu quyền, tra thao tác cụ thể bị từ chối và hướng dẫn học viên bổ sung quyền trong tài khoản của họ. Tài nguyên cần quyền xem trong [cấu hình AWS](aws/terraform/main.tf) và [cấu hình Google Cloud](gcp/terraform/main.tf).
5. Nếu học viên mất checkout hoặc cần dọn một bản CLI cũ chưa có biên nhận, hướng dẫn học viên xác nhận tài nguyên trong cloud console của họ trước khi xóa.
