# Hồ sơ minh chứng Tuần 3 (`tuan_3/evidence/`)

## 1. Minh chứng JSON đã thu thập từ AWS CLI (`Account ID: 246409002077`, `us-east-1`)

- [glue_tags_verification.json](glue_tags_verification.json): Kết quả `aws glue get-tags` xác nhận đủ 4 tags (`Project`, `Owner`, `Environment`, `Week`) cho Glue Crawler và Glue Job Tuần 2.
- [raw_v3_head_object.json](raw_v3_head_object.json): Metadata tệp `s3://benchmark-raw-24110275/dataset_v3/csv/orders_5m.csv` (`393.718.879 byte`, `AES256`).
- [week3_conversion_manifest.json](week3_conversion_manifest.json): Manifest 18 biến thể đầu ra cho tập `5.000.000` dòng.
- [cloudwatch_monitoring_snapshot.json](cloudwatch_monitoring_snapshot.json): Snapshot CloudWatch Dashboard `BenchmarkDataFormats-24110275-Live`, metrics Athena/Glue và log groups `/aws-glue/jobs/logs-v2`.
- [security_audit_snapshot.json](security_audit_snapshot.json): Kết quả Security Audit trực tiếp trên S3 BPA/AES256/Tags, `LabRole`, Athena Workgroup và Glue v3 Tags.
- [cloudformation_iac_snapshot.json](cloudformation_iac_snapshot.json): Trạng thái triển khai `CREATE_COMPLETE` và `Outputs` của stack `benchmark-formats-iac-w3`.

## 2. Ảnh chụp AWS Management Console (`Account ID: 2464-0900-2077`, `N. Virginia`)

- [01_glue_crawler_tags.png](01_glue_crawler_tags.png): AWS Glue Console hiển thị Crawler `benchmark-raw-v3-crawler` trạng thái `READY`, `LabRole` và tab `Tags (4)` (`Project`, `Environment`, `Owner`, `Week=Week3`).
- [02_cloudwatch_dashboard.png](02_cloudwatch_dashboard.png): Amazon CloudWatch Dashboard `BenchmarkDataFormats-24110275-Live` hiển thị metrics `ProcessedBytes` của Athena Workgroup `benchmark-wg` và tasks của Glue Job.
- [03_cloudformation_stack_complete.png](03_cloudformation_stack_complete.png): AWS CloudFormation Console hiển thị stack `benchmark-formats-iac-w3` với 6 tài nguyên đạt `CREATE_COMPLETE`.
- [04_athena_recent_queries_5m.png](04_athena_recent_queries_5m.png): Amazon Athena Query Editor (`benchmark-wg`) tab `Recent queries` hiển thị loạt truy vấn thử nghiệm `Q1–Q8` trạng thái `Completed`, kèm `Run time` và `Data scanned`.
