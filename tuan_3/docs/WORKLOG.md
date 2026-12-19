# Nhật ký công việc theo phiên Tuần 3 (18/12/2026 – 25/12/2026)

- **Sinh viên thực hiện:** Trần Hữu Lộc (`24110275`)
- **Lớp học phần:** `261CLCO332779_04`
- **Tổng thời gian Tuần 3:** **8,5 giờ** (ghi nhận chi tiết theo 4 phiên làm việc, đạt mức tối thiểu ≥ 8 giờ/tuần/sinh viên)

## Bảng nhật ký theo từng phiên làm việc

| Phiên | Ngày | Bắt đầu | Kết thúc | Số giờ | Nội dung thực hiện | Minh chứng kiểm chứng |
| :-: | --- | :-: | :-: | ---: | --- | --- |
| `S01` | 19/12/2026 | 08:00 | 10:00 | 2,00 | Rà soát góp ý Tuần 2; bổ sung bằng chứng `aws glue get-tags` cho Glue Crawler/Job Tuần 2; sinh và upload tập dữ liệu `5.000.000` dòng (`375,48 MiB`) lên S3 Raw | [glue_tags_verification.json](../evidence/glue_tags_verification.json) · [01_generate_upload_dataset_5m.py](../scripts/01_generate_upload_dataset_5m.py) |
| `S02` | 19/12/2026 | 10:15 | 12:30 | 2,25 | Chạy `benchmark-raw-v3-crawler` và `benchmark-convert-formats-5m-job` (`402s` `SUCCEEDED`); đăng ký & kiểm chứng 18 bảng 5M dòng; chạy thử bộ 8 truy vấn benchmark (56 lượt) trên Athena | [convert_formats_5m_job.py](../glue/convert_formats_5m_job.py) · [athena_5m_validation.csv](../results/athena_5m_validation.csv) · [athena_8queries_trial.csv](../results/athena_8queries_trial.csv) |
| `S03` | 19/12/2026 | 13:30 | 16:00 | 2,50 | Tạo CloudWatch Dashboard (`BenchmarkDataFormats-24110275-Live`), thu thập logs/metrics; chạy Security Audit; viết và triển khai CloudFormation stack `benchmark-formats-iac-w3` (`CREATE_COMPLETE`) | [benchmark-stack.json](../infrastructure/benchmark-stack.json) · [04_monitoring_security_iac.ps1](../scripts/04_monitoring_security_iac.ps1) · [cloudformation_iac_snapshot.json](../evidence/cloudformation_iac_snapshot.json) |
| `S04` | 19/12/2026 | 16:15 | 18:00 | 1,75 | Viết báo cáo kỹ thuật Tuần 3, báo cáo Security Audit, hoàn thiện README và kiểm tra chéo số liệu | [FINAL_REPORT.md](FINAL_REPORT.md) · [SECURITY_AUDIT.md](SECURITY_AUDIT.md) · [tuan_3/README.md](../README.md) |
| | **Tổng cộng** | | | **8,50** | | |
