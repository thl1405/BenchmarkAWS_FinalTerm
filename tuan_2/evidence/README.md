# Hồ sơ minh chứng Tuần 2 (`tuan_2/evidence/`)

## 1. Minh chứng JSON đã thu thập từ AWS CLI

- [raw_v2_head_object.json](raw_v2_head_object.json): Metadata object `s3://benchmark-raw-24110275/dataset_v2/csv/orders_2m.csv` (`ContentLength = 156646758`, `ServerSideEncryption = AES256`).
- [glue_week2_snapshot.json](glue_week2_snapshot.json): Snapshot trực tiếp cấu hình và kết quả chạy của Crawler `benchmark-raw-v2-crawler` và Glue ETL Job `benchmark-convert-formats-job` (`JobRunState = SUCCEEDED`, `ExecutionTime = 212s`, `WorkerType = G.1X`, `NumberOfWorkers = 2`, `MaxConcurrentRuns = 1`, `LabRole`).
- [week2_conversion_manifest.json](week2_conversion_manifest.json): Manifest ghi nhận đủ 18 biến thể đầu ra (`15` không phân vùng + `3` phân vùng) với `total_rows = 2000000`.

## 2. Ảnh chụp AWS Console khuyến nghị bổ sung

Bạn có thể mở AWS Console (`us-east-1`, `Account ID: 2464-0900-2077`) chụp thêm ảnh lưu vào thư mục này nếu muốn đính kèm vào báo cáo Word/PDF Tuần 2:
- `01_glue_job_runs_succeeded.png`: AWS Glue → ETL jobs → `benchmark-convert-formats-job` → tab **Runs** (`Succeeded`, `212s`).
- `02_s3_processed_formats.png`: S3 `benchmark-processed-24110275` hiển thị các thư mục `csv/`, `json/`, `parquet/`, `orc/`, `avro/`, `partitioned/`.
- `03_athena_week2_tables.png`: Athena Query editor hiển thị 18 bảng `orders_w2_*` trong `benchmark_formats_db` và lịch sử `SUCCEEDED`.
