# Hồ sơ minh chứng Tuần 1 (`tuan_1/evidence/`)

## 1. Minh chứng CLI & JSON đã thu thập từ AWS Learner Lab

- [aws_foundation_snapshot.json](aws_foundation_snapshot.json): Snapshot trực tiếp lúc `2026-12-06 15:55:32 +07:00`, ghi nhận `Account ID = 246409002077`, `Region = us-east-1`, `LabRole`, 3 S3 buckets (kèm Block Public Access, `AES256`, 4 Tags), Glue DB `benchmark_formats_db` (kèm Tags) và Athena Workgroup `benchmark-wg` (`BytesScannedCutoffPerQuery = 1073741824`).
- [athena_baseline_executions.json](athena_baseline_executions.json): Snapshot xác thực tệp CSV `orders_baseline_50k.csv` (`3.832.196 byte`, ETag), bảng Glue `raw_orders_baseline` (12 cột), DDL `QueryExecutionId` và toàn bộ 5 `QueryExecutionId` cùng `DataScannedInBytes` của Tuần 1.
- [cli_verification_log.txt](cli_verification_log.txt): Toàn bộ output lệnh kiểm tra CLI từ [03_verify_foundation.ps1](../scripts/03_verify_foundation.ps1).

## 2. Ảnh chụp AWS Management Console (`Account ID: 2464-0900-2077`, `N. Virginia`)

- [01_s3_raw_tags_encryption.jpg](01_s3_raw_tags_encryption.jpg): Bucket `benchmark-raw-24110275` hiển thị 4 User-defined tags (`Environment=LearnerLab`, `Owner=24110275`, `Project=BenchmarkDataFormats`, `Week=Week1`) và `Default encryption: SSE-S3`.
- [02_s3_buckets_list.jpg](02_s3_buckets_list.jpg): Danh sách 3 S3 buckets (`benchmark-raw-24110275`, `benchmark-processed-24110275`, `benchmark-athena-results-24110275`) tại `US East (N. Virginia) us-east-1` và thời gian tạo `December 6, 2026 (UTC+07:00)`.
- [03_glue_table_overview.jpg](03_glue_table_overview.jpg): AWS Glue Catalog Explorer hiển thị database `benchmark_formats_db`, bảng `raw_orders_baseline` và Location S3.
- [04_glue_table_schema.jpg](04_glue_table_schema.jpg): Chi tiết Schema 12 cột (`order_id` đến `customer_tier`) của bảng `raw_orders_baseline`.
- [05_athena_workgroups_list.jpg](05_athena_workgroups_list.jpg): Danh sách Athena Workgroups gồm `benchmark-wg` trạng thái `Turned on`.
- [06_athena_workgroup_details.jpg](06_athena_workgroup_details.jpg): Chi tiết Workgroup `benchmark-wg` (`Override client side settings: Turned on`, `Publish metrics to Amazon CloudWatch: Turned on`, `Location of query result: s3://benchmark-athena-results-24110275/queries/`, `Created on: 2026-12-06T15:55:30.425+07:00`) và tab `Execution controls` hiển thị rõ `Data scanned limit: 1 Gigabytes GB`.
