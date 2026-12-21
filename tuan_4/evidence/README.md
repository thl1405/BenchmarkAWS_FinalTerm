# Hồ sơ minh chứng Tuần 4 (`tuan_4/evidence/`)

- [glue_5m_job_run_402s.txt](glue_5m_job_run_402s.txt) và [glue_5m_job_run_402s.json](glue_5m_job_run_402s.json): Output trực tiếp lệnh `aws glue get-job-run` xác thực con số **`ExecutionTime: 402 seconds`** (`DPUSeconds: 804.0`, `JobRunState: SUCCEEDED`) của `benchmark-convert-formats-5m-job` (xử lý góp ý III.2 Tuần 3).
- [glue_w4_file_size_job_run.json](glue_w4_file_size_job_run.json): Output xác thực `benchmark-small-vs-compacted-job` (`ExecutionTime: 118 seconds`, `SUCCEEDED`, `G.1X`, 2 workers).
- [week4_file_size_manifest.json](week4_file_size_manifest.json): Manifest 3 layout Parquet (`small_200`, `medium_16`, `compacted_2`).
- [cloudwatch_datapoints_snapshot.json](cloudwatch_datapoints_snapshot.json): Snapshot CloudWatch 72 giờ có **`Datapoints` thật** (`6` điểm `ProcessedBytes`, `6` điểm `EngineExecutionTime`, `2` điểm `glue.driver.aggregate.numCompletedTasks` — xử lý góp ý III.1 Tuần 3).
- [cost_explorer_snapshot.json](cost_explorer_snapshot.json): Dữ liệu chi phí thực tế `aws ce get-cost-and-usage` từ `2026-12-01` đến `2026-12-22`.
- [cleanup_verification.json](cleanup_verification.json): Xác nhận xóa stack test `benchmark-formats-iac-w3` (`DELETE_COMPLETE`) và `0` EC2/RDS/Glue đang chạy (`idle_compute_cost_risk: NONE`).
