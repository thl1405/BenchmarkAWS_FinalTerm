# Hồ sơ minh chứng Tuần 4 (`tuan_4/evidence/`)

## Ảnh chụp AWS Console (`Account ID: 2464-0900-2077`, `us-east-1`)

- [01_cloudwatch_dashboard_datapoints.png](01_cloudwatch_dashboard_datapoints.png): CloudWatch Dashboard `BenchmarkDataFormats-24110275-Live` khung `3d` hiện rõ dữ liệu thật trên cả 3 biểu đồ (`EngineExecutionTime`, `ProcessedBytes`, và Glue `Completed Tasks` cho job 5M và `small-vs-compacted` — xử lý góp ý III.1 Tuần 3).
- [02_glue_5m_job_402s.png](02_glue_5m_job_402s.png): AWS Glue ETL job `benchmark-convert-formats-5m-job` (tab `Runs`) xác nhận **`Succeeded`**, **`6 minutes 42 seconds` (`402` giây)**, `G.1X`, `2` workers, `Glue 4.0`, Run ID `jr_5c39bcd6360c568e29739114c0c0bfd830d8fae9a039da034f41a30231f85d03` (củng cố góp ý III.2 Tuần 3).
- [03_cfn_deleted_cleanup.png](03_cfn_deleted_cleanup.png): CloudFormation → `Stacks` (lọc `Deleted`) xác nhận stack test `benchmark-formats-iac-w3` ở trạng thái **`DELETE_COMPLETE`**.
- [04_cost_explorer_dec2026.png](04_cost_explorer_dec2026.png): Cost Explorer giai đoạn `2026-12-01 — 2026-12-21` (Group by Service) ghi nhận tổng chi phí **`0,37 USD`** trên 8 service (`Glue`, `Athena`, `CloudWatch`, `S3`, ...).
- [05_s3_v4_file_size.png](05_s3_v4_file_size.png): Amazon S3 `benchmark-processed-24110275/v4/file_size/` hiện đủ 3 thư mục thí nghiệm `compacted_2/`, `medium_16/`, `small_200/`.

## Snapshot CLI / JSON đối chiếu

- [glue_5m_job_run_402s.txt](glue_5m_job_run_402s.txt) và [glue_5m_job_run_402s.json](glue_5m_job_run_402s.json): Output trực tiếp lệnh `aws glue get-job-run` xác thực con số **`ExecutionTime: 402 seconds`** (`DPUSeconds: 804.0`, `JobRunState: SUCCEEDED`) của `benchmark-convert-formats-5m-job` (xử lý góp ý III.2 Tuần 3).
- [glue_w4_file_size_job_run.json](glue_w4_file_size_job_run.json): Output xác thực `benchmark-small-vs-compacted-job` (`ExecutionTime: 118 seconds`, `SUCCEEDED`, `G.1X`, 2 workers).
- [week4_file_size_manifest.json](week4_file_size_manifest.json): Manifest 3 layout Parquet (`small_200`, `medium_16`, `compacted_2`).
- [cloudwatch_datapoints_snapshot.json](cloudwatch_datapoints_snapshot.json): Snapshot CloudWatch 72 giờ có **`Datapoints` thật** (`6` điểm `ProcessedBytes`, `6` điểm `EngineExecutionTime`, `2` điểm `glue.driver.aggregate.numCompletedTasks` — xử lý góp ý III.1 Tuần 3).
- [cost_explorer_snapshot.json](cost_explorer_snapshot.json): Dữ liệu chi phí thực tế `aws ce get-cost-and-usage` từ `2026-12-01` đến `2026-12-22`.
- [cleanup_verification.json](cleanup_verification.json): Xác nhận xóa stack test `benchmark-formats-iac-w3` (`DELETE_COMPLETE`) và `0` EC2/RDS/Glue đang chạy (`idle_compute_cost_risk: NONE`).
