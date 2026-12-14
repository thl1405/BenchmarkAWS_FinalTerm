# Hồ sơ minh chứng Tuần 2 (`tuan_2/evidence/`)

## 1. Minh chứng JSON đã thu thập từ AWS CLI

- [raw_v2_head_object.json](raw_v2_head_object.json): Metadata object `s3://benchmark-raw-24110275/dataset_v2/csv/orders_2m.csv` (`ContentLength = 156646758`, `ServerSideEncryption = AES256`).
- [glue_week2_snapshot.json](glue_week2_snapshot.json): Snapshot trực tiếp cấu hình và kết quả chạy của Crawler `benchmark-raw-v2-crawler` và Glue ETL Job `benchmark-convert-formats-job` (`JobRunState = SUCCEEDED`, `ExecutionTime = 212s`, `WorkerType = G.1X`, `NumberOfWorkers = 2`, `MaxConcurrentRuns = 1`, `LabRole`).
- [week2_conversion_manifest.json](week2_conversion_manifest.json): Manifest ghi nhận đủ 18 biến thể đầu ra (`15` không phân vùng + `3` phân vùng) với `total_rows = 2000000`.

## 2. Ảnh chụp AWS Management Console (`Account ID: 2464-0900-2077`, `N. Virginia`)

- [01_glue_job_runs_succeeded.png](01_glue_job_runs_succeeded.png): AWS Glue Console hiển thị job `benchmark-convert-formats-job` trạng thái `Succeeded` (`3 m 32 s`, `2 DPUs`, `G.1X`, `Glue version 4.0`, `Start time: 12/14/2026 16:57:56`).
- [02_s3_processed_formats.png](02_s3_processed_formats.png): Amazon S3 Console hiển thị bucket `benchmark-processed-24110275` với đủ 7 thư mục (`_metadata/`, `avro/`, `csv/`, `json/`, `orc/`, `parquet/`, `partitioned/`).
- [03_athena_week2_tables.png](03_athena_week2_tables.png): Amazon Athena Query Editor (Workgroup `benchmark-wg`, Database `benchmark_formats_db`) hiển thị 20 bảng gồm `crawled_csv`, `raw_orders_baseline` và 18 bảng `orders_w2_*`.
