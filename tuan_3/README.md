# Tuần 3: Tập dữ liệu 5M dòng, CloudWatch, Security Audit, IaC & Thử nghiệm 8 Truy vấn — Đo lường hiệu năng định dạng dữ liệu trên AWS (Data & Analytics)

Trần Hữu Lộc (`24110275`), lớp `261CLCO332779_04`, học phần Cloud Computing – Đợt 2, HK1 2026–2027. GVHD: ThS. Huỳnh Xuân Phụng.

[Tổng quan dự án](../README.md) · [Hồ sơ Tuần 2](../tuan_2/README.md) · [Báo cáo kỹ thuật Tuần 3](docs/FINAL_REPORT.md) · [Security Audit](docs/SECURITY_AUDIT.md) · [Nhật ký theo phiên](docs/WORKLOG.md)

## Mục tiêu và phần đã thực hiện

Tuần 3 hoàn thiện tích hợp, giám sát, bảo mật, tự động hóa IaC và xử lý trọn vẹn 4 góp ý từ Tuần 2 trên **AWS Learner Lab** (`Account ID: 246409002077`, vùng `us-east-1`, IAM `LabRole`):

| Phần việc | Sản phẩm | Cách kiểm chứng |
| --- | --- | --- |
| Mở rộng dữ liệu khung `300 MB – 1 GB` | [01_generate_upload_dataset_5m.py](scripts/01_generate_upload_dataset_5m.py), `orders_5m.csv` (`375,48 MiB`) | [raw_v3_head_object.json](evidence/raw_v3_head_object.json) |
| Glue Crawler & Glue ETL 5M dòng | [convert_formats_5m_job.py](glue/convert_formats_5m_job.py), `402s` `SUCCEEDED` | [s3_storage_5m_benchmark.csv](results/s3_storage_5m_benchmark.csv) · [18/18 bảng Athena](results/athena_5m_validation.csv) |
| Bổ sung minh chứng Glue Tags | `aws glue get-tags` cho Crawler/Job Tuần 2–3 | [glue_tags_verification.json](evidence/glue_tags_verification.json) · [01_glue_crawler_tags.png](evidence/01_glue_crawler_tags.png) |
| Giám sát CloudWatch | Dashboard `BenchmarkDataFormats-24110275-Live` | [cloudwatch_monitoring_snapshot.json](evidence/cloudwatch_monitoring_snapshot.json) · [02_cloudwatch_dashboard.png](evidence/02_cloudwatch_dashboard.png) |
| Rà soát Bảo mật & Quyền | [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md) | [security_audit_snapshot.json](evidence/security_audit_snapshot.json) |
| CloudFormation IaC | [benchmark-stack.json](infrastructure/benchmark-stack.json) (`CREATE_COMPLETE`) | [cloudformation_iac_snapshot.json](evidence/cloudformation_iac_snapshot.json) · [03_cloudformation_stack_complete.png](evidence/03_cloudformation_stack_complete.png) |
| Thử nghiệm bộ 8 truy vấn Benchmark | [03_register_and_trial_benchmark.py](scripts/03_register_and_trial_benchmark.py) (`56/56` `SUCCEEDED`) | [athena_8queries_trial.csv](results/athena_8queries_trial.csv) · [04_athena_recent_queries_5m.png](evidence/04_athena_recent_queries_5m.png) |

## Phân công và nhật ký theo phiên (Tuần 3)

| Phiên | Ngày | Thời gian | Số giờ | Công việc chính |
| :-: | --- | :-: | ---: | --- |
| `S01` | 19/12/2026 | 08:00 – 10:00 | 2,00 | Kiểm chứng Glue Tags Tuần 2; sinh và nạp tập dữ liệu `5.000.000` dòng (`375,48 MiB`) |
| `S02` | 19/12/2026 | 10:15 – 12:30 | 2,25 | Chạy Glue Crawler & ETL `5M` (`402s` `SUCCEEDED`); kiểm chứng 18 bảng và thử nghiệm 8 truy vấn Athena |
| `S03` | 19/12/2026 | 13:30 – 16:00 | 2,50 | Dựng CloudWatch Dashboard, thu thập logs/metrics, Security Audit & triển khai CloudFormation (`CREATE_COMPLETE`) |
| `S04` | 19/12/2026 | 16:15 – 18:00 | 1,75 | Hoàn thiện báo cáo Tuần 3, báo cáo Security Audit và đối chiếu số liệu |
| | **Tổng cộng** | | **8,50** | |

Chi tiết xem [WORKLOG.md](docs/WORKLOG.md) và [worklog.csv](worklog.csv).

## Mở rộng dữ liệu 5.000.000 dòng & Dung lượng S3

Tập nguồn `orders_5m.csv` có kích thước **393.718.879 byte** (`375,48 MiB`), gấp 2,5 lần tập Tuần 2 và nằm gọn trong ngưỡng `300 MB – 1 GB`. Toàn bộ **18/18 bảng** (`orders_w3_*`) trên Athena đều trả về chính xác `5.000.000` dòng. Vì `orders_w3_json_none` có kích thước `1.186,10 MiB` (`1,16 GiB`), Workgroup `benchmark-wg` được nâng giới hạn quét từ `1 GiB` lên **`2 GiB`** (`2.147.483.648 byte`).

| Định dạng | Không nén (`none`) | Nén nhanh (`snappy`/`gzip`) | Nén chặt (`gzip`/`bzip2`/`zlib`/`deflate`) | Phân vùng (`24 tháng`) |
| --- | ---: | ---: | ---: | ---: |
| **CSV** | 370,71 MiB | 95,08 MiB (`gzip`) | 56,47 MiB (`bzip2`) | 83,02 MiB (`csv_gzip`) |
| **JSON** | 1.186,10 MiB | 120,06 MiB (`gzip`) | 59,97 MiB (`bzip2`) | — |
| **Parquet** | 107,72 MiB | 77,49 MiB (`snappy`) | 60,80 MiB (`gzip`) | 74,85 MiB (`parquet_snappy`) |
| **ORC** | 163,44 MiB | 97,43 MiB (`snappy`) | 72,09 MiB (`zlib`) | 85,72 MiB (`orc_snappy`) |
| **Avro** | 415,26 MiB | 165,51 MiB (`snappy`) | 108,83 MiB (`deflate`) | — |

## Kết quả thử nghiệm bộ 8 truy vấn (5.000.000 dòng)

Bảng đối chiếu 4 truy vấn tiêu biểu trên 7 biến thể đại diện từ [athena_8queries_trial.csv](results/athena_8queries_trial.csv):

| Truy vấn | `CSV (None)` | `CSV (GZIP)` | `JSON (GZIP)` | `Avro (Snappy)` | `ORC (Snappy)` | `Parquet (Snappy)` | `Parquet (Snappy + Part)` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Q1_Full_Count` | `890 ms` / `370,71 MiB` | `1.416 ms` / `95,08 MiB` | `1.768 ms` / `120,06 MiB` | `1.041 ms` / `165,66 MiB` | `678 ms` / `0,06 MiB` | `572 ms` / **`0 MiB`** | `977 ms` / **`0 MiB`** |
| `Q2_Single_Col_Sum` | `883 ms` / `370,71 MiB` | `1.792 ms` / `95,08 MiB` | `4.638 ms` / `120,06 MiB` | `1.441 ms` / `165,66 MiB` | `903 ms` / `23,60 MiB` | `914 ms` / `23,55 MiB` | `1.222 ms` / `23,55 MiB` |
| `Q4_Filter_Category_Pushdown` | `892 ms` / `370,71 MiB` | `1.871 ms` / `95,08 MiB` | `5.418 ms` / `120,06 MiB` | `1.110 ms` / `165,66 MiB` | `1.030 ms` / `25,74 MiB` | **`591 ms`** / **`13,34 MiB`** | `1.092 ms` / `16,65 MiB` |
| `Q5_Partition_Month_Filter` | `1.093 ms` / `370,71 MiB` | `2.118 ms` / `95,08 MiB` | `5.098 ms` / `120,06 MiB` | `1.073 ms` / `165,65 MiB` | `847 ms` / `33,36 MiB` | `711 ms` / `28,38 MiB` | `807 ms` / **`1,04 MiB`** |

![Dung lượng quét 8 truy vấn thử nghiệm Tuần 3](results/charts/01_w3_trial_data_scanned_8q.png)

*Hình 1. Dung lượng dữ liệu quét (MiB) trên 8 truy vấn thử nghiệm giữa 7 biến thể định dạng (5.000.000 dòng).*

![Thời gian thực thi 8 truy vấn thử nghiệm Tuần 3](results/charts/02_w3_trial_exec_time_8q.png)

*Hình 2. Thời gian thực thi engine (ms) trên 8 truy vấn thử nghiệm giữa 7 biến thể định dạng (5.000.000 dòng).*

## CloudWatch, Security Audit & CloudFormation IaC

- **CloudWatch Monitoring:** Dashboard `BenchmarkDataFormats-24110275-Live` theo dõi `EngineExecutionTime`, `TotalExecutionTime`, `ProcessedBytes` (`AWS/Athena`, `benchmark-wg`) và task metrics của Glue Job; log groups `/aws-glue/jobs/logs-v2` được lưu tại [cloudwatch_monitoring_snapshot.json](evidence/cloudwatch_monitoring_snapshot.json).
- **Security Audit:** Toàn bộ 3 S3 buckets đều bật Block Public Access (4 cờ), mã hóa `AES256`, gắn 4 tags; Glue Crawler & Job Tuần 2–3 đều có đủ 4 tags; Workgroup `benchmark-wg` bật `EnforceWorkGroupConfiguration = true` và giới hạn `2 GiB`; dùng `LabRole`. Chi tiết xem [SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md).
- **CloudFormation IaC:** Stack `benchmark-formats-iac-w3` triển khai từ [benchmark-stack.json](infrastructure/benchmark-stack.json) đạt **`CREATE_COMPLETE`** với 6 tài nguyên chuẩn hóa ([cloudformation_iac_snapshot.json](evidence/cloudformation_iac_snapshot.json)).

## Kết luận và bước tiếp theo

Tuần 3 đã hoàn tất mở rộng tập dữ liệu lên `375,48 MiB` (`5.000.000` dòng), bổ sung đầy đủ minh chứng Glue Tags, ghi nhận worklog theo 4 phiên (`8,50 giờ`), thiết lập CloudWatch, Security Audit, CloudFormation (`CREATE_COMPLETE`) và chạy thử nghiệm `56/56` lượt truy vấn benchmark thành công.

**Tuần 4 (25/12 – 01/01)** sẽ chạy benchmark chính thức (lặp lại nhiều lượt trên đủ 18 biến thể và kiểm thử file nhỏ vs file gộp), thống kê chi phí AWS Cost Explorer, viết báo cáo khuyến nghị, dọn dẹp tài nguyên IaC/test và quay video demo ≤ 10 phút.

## Liên kết minh chứng

- **Báo cáo kỹ thuật Tuần 3:** [tuan_3/docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)
- **Báo cáo Rà soát Bảo mật & Quyền:** [tuan_3/docs/SECURITY_AUDIT.md](docs/SECURITY_AUDIT.md)
- **CloudFormation IaC Template:** [tuan_3/infrastructure/benchmark-stack.json](infrastructure/benchmark-stack.json)
- **Glue ETL 5M & Scripts:** [tuan_3/glue/convert_formats_5m_job.py](glue/convert_formats_5m_job.py) · [tuan_3/scripts/](scripts/)
- **CSV & Biểu đồ Tuần 3:** [tuan_3/results/](results/)
- **4 ảnh Console & Snapshots CloudWatch, Security, IaC, Glue Tags:** [tuan_3/evidence/](evidence/)
- **Nhật ký theo phiên (8,50 giờ):** [tuan_3/docs/WORKLOG.md](docs/WORKLOG.md) · [tuan_3/worklog.csv](worklog.csv)
