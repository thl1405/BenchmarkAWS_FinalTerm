# Hướng dẫn lưu trữ ảnh minh chứng Tuần 1

Theo yêu cầu của giảng viên, mọi ảnh chụp màn hình AWS Console hoặc CLI cần **hiển thị rõ**:
1. **AWS Account ID** (góc trên bên phải Console hoặc kết quả `aws sts get-caller-identity`).
2. **Region** (`us-east-1` hoặc `us-west-2`).
3. **Thời gian thực hiện** (đồng hồ hệ thống Windows hoặc timestamp trong CLI).

## Danh sách ảnh cần chụp và lưu vào thư mục này (`tuan_1/evidence/`)

- `01_aws_identity_region.png` — Kết quả chạy `tuan_1/scripts/03_verify_foundation.ps1` (hoặc `aws sts get-caller-identity`).
- `02_s3_buckets_tags.png` — Danh sách 3 S3 buckets (`benchmark-raw-24110275`, `benchmark-processed-24110275`, `benchmark-athena-results-24110275`) và tab **Properties → Tags** (`Project`, `Owner`).
- `03_glue_database.png` — AWS Glue Console hiển thị database `benchmark_formats_db`.
- `04_athena_workgroup_limit.png` — Amazon Athena Console hiển thị Workgroup `benchmark-wg` với cấu hình **Per-query data usage control (1 GB)**.
- `05_architecture_diagram.png` — Ảnh xuất từ sơ đồ kiến trúc (Draw.io / Excalidraw / Mermaid).
