# Hồ sơ minh chứng Tuần 1 (`tuan_1/evidence/`)

## 1. Minh chứng CLI & JSON đã thu thập tự động từ AWS Learner Lab

- [aws_foundation_snapshot.json](aws_foundation_snapshot.json): Snapshot trực tiếp lúc `2026-12-06 15:55:32 +07:00`, ghi nhận `Account ID = 246409002077`, `Region = us-east-1`, `LabRole`, 3 S3 buckets (kèm Block Public Access, `AES256`, 4 Tags), Glue DB `benchmark_formats_db` (kèm Tags) và Athena Workgroup `benchmark-wg` (`BytesScannedCutoffPerQuery = 1073741824`).
- [athena_baseline_executions.json](athena_baseline_executions.json): Snapshot xác thực tệp CSV `orders_baseline_50k.csv` (`3.832.196 byte`, ETag), bảng Glue `raw_orders_baseline` (12 cột), DDL `QueryExecutionId` và toàn bộ 5 `QueryExecutionId` cùng `DataScannedInBytes` của Tuần 1.
- [cli_verification_log.txt](cli_verification_log.txt): Toàn bộ output lệnh kiểm tra CLI từ [03_verify_foundation.ps1](../scripts/03_verify_foundation.ps1).

## 2. Ảnh chụp màn hình AWS Console khuyến nghị bổ sung

Khi nộp báo cáo phản biện/hội đồng, bạn có thể mở **AWS Management Console** (chọn `us-east-1`) và chụp thêm các ảnh sau vào thư mục này (hiển thị rõ **Account ID `246409002077`**, **Region `us-east-1`** và **đồng hồ hệ thống**):

- `01_s3_buckets_tags.png` — Danh sách 3 S3 buckets và tab **Properties → Tags** (`Project`, `Owner`, `Environment`, `Week`).
- `02_glue_database_table.png` — AWS Glue Console hiển thị database `benchmark_formats_db` và bảng `raw_orders_baseline`.
- `03_athena_workgroup_limit.png` — Amazon Athena Console hiển thị Workgroup `benchmark-wg` với **Per-query data usage control = 1 GB** và **Recent queries** (`SUCCEEDED`).
