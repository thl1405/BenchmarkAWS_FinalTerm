# Báo cáo Rà soát Bảo mật và Quyền (Security Audit — Tuần 3)

- **Thời điểm kiểm chứng trực tiếp:** `2026-12-19 11:41:38 +07:00`
- **AWS Account ID:** `246409002077` · **Region:** `us-east-1`
- **Nguồn dữ liệu đối chiếu:** [security_audit_snapshot.json](../evidence/security_audit_snapshot.json) và [glue_tags_verification.json](../evidence/glue_tags_verification.json)

## 1. Kiểm tra Amazon S3 (3 Buckets chính)

| Bucket | Block Public Access (4 cờ) | Mã hóa mặc định | Số lượng Tags | Trạng thái |
| --- | :-: | :-: | :-: | --- |
| `benchmark-raw-24110275` | `true` (đủ 4/4 cờ) | `AES256` (`SSE-S3`) | 4 (`Project`, `Owner`, `Environment`, `Week`) | Đạt |
| `benchmark-processed-24110275` | `true` (đủ 4/4 cờ) | `AES256` (`SSE-S3`) | 4 (`Project`, `Owner`, `Environment`, `Week`) | Đạt |
| `benchmark-athena-results-24110275` | `true` (đủ 4/4 cờ) | `AES256` (`SSE-S3`) | 4 (`Project`, `Owner`, `Environment`, `Week`) | Đạt |

## 2. Kiểm tra IAM Role & Tuân thủ AWS Learner Lab

- **Service Role sử dụng:** `arn:aws:iam::246409002077:role/LabRole` (sử dụng role dựng sẵn, không tạo thêm IAM User hay IAM Role mới).
- **Vùng triển khai:** Toàn bộ tài nguyên nằm trong `us-east-1`.

## 3. Kiểm tra AWS Glue Tags (Bổ sung theo góp ý Tuần 2)

| Tài nguyên Glue | ARN | 4 Tags xác nhận (`Project`, `Owner`, `Environment`, `Week`) |
| --- | --- | --- |
| `benchmark-raw-v2-crawler` | `arn:aws:glue:us-east-1:246409002077:crawler/benchmark-raw-v2-crawler` | Đủ 4 tags (`Week=Week2`) |
| `benchmark-convert-formats-job` | `arn:aws:glue:us-east-1:246409002077:job/benchmark-convert-formats-job` | Đủ 4 tags (`Week=Week2`) |
| `benchmark-raw-v3-crawler` | `arn:aws:glue:us-east-1:246409002077:crawler/benchmark-raw-v3-crawler` | Đủ 4 tags (`Week=Week3`) |
| `benchmark-convert-formats-5m-job` | `arn:aws:glue:us-east-1:246409002077:job/benchmark-convert-formats-5m-job` | Đủ 4 tags (`Week=Week3`) |

## 4. Kiểm tra Amazon Athena Workgroup (`benchmark-wg`)

- **State:** `ENABLED`
- **EnforceWorkGroupConfiguration (`Override client side settings`):** `true` — ngăn người dùng phía client ghi đè cấu hình hoặc bỏ qua giới hạn quét.
- **BytesScannedCutoffPerQuery:** `2.147.483.648 byte` (`2 GiB`) — nâng từ `1 GiB` lên `2 GiB` trong Tuần 3 để vừa bảo vệ ngân sách Learner Lab, vừa cho phép kiểm chứng bảng `orders_w3_json_none` (`1,24 GB`) của tập 5.000.000 dòng.
- **PublishCloudWatchMetricsEnabled:** `true` — đẩy đầy đủ metrics sang CloudWatch.
