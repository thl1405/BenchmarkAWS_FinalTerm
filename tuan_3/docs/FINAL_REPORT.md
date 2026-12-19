# Báo cáo tiến độ Tuần 3 — Mở rộng 5M dòng, CloudWatch, Security Audit, IaC & Thử nghiệm 8 Truy vấn

## TÓM TẮT

Tuần 3 tập trung hoàn thiện **4 yêu cầu trọng tâm** từ nhận xét Tuần 2 và kế hoạch học phần trên **AWS Academy Learner Lab** (`Account ID: 246409002077`, `us-east-1`, `LabRole`):
1. **Mở rộng dữ liệu vào đúng khung `300 MB – 1 GB`:** Sinh và nạp tập `orders_5m.csv` gồm **5.000.000 bản ghi** (`393.718.879 byte` = `375,48 MiB`), chạy Glue Crawler (`benchmark-raw-v3-crawler`) và Glue ETL Job (`benchmark-convert-formats-5m-job`, `402 giây` `SUCCEEDED`) tạo đủ 18 bảng (`orders_w3_*`), xác nhận `18/18` bảng khớp `5.000.000` dòng trên Athena.
2. **Bổ sung minh chứng Tags cho Glue & Security Audit:** Kiểm tra bằng `aws glue get-tags` cho cả Crawler và Job Tuần 2–3, xác thực S3 Block Public Access (4 cờ), mã hóa `AES256`, `LabRole` và Workgroup `benchmark-wg`.
3. **Giám sát CloudWatch & CloudFormation IaC:** Tạo CloudWatch Dashboard `BenchmarkDataFormats-24110275-Live`, đọc metrics/logs thực tế của Athena & Glue; đóng gói hạ tầng thành template [benchmark-stack.json](../infrastructure/benchmark-stack.json) và triển khai stack `benchmark-formats-iac-w3` đạt **`CREATE_COMPLETE`**.
4. **Chạy thử bộ 8 truy vấn Benchmark:** Thực thi **56 lượt truy vấn** (8 câu SQL × 7 biến thể đại diện) đạt `56/56` `SUCCEEDED`. Kết quả cho thấy `Parquet (Snappy + Partitioned)` chỉ quét **`1.090.292 byte`** (`1,04 MiB`) cho truy vấn lọc theo tháng (`Q5`), giảm **99,72%** so với `CSV (None)` (`388.724.812 byte`).

---

## CHƯƠNG 1. MỞ RỘNG DỮ LIỆU 5 TRIỆU DÒNG & DUNG LƯỢNG S3

Tập dữ liệu `orders_5m.csv` (`393.718.879 byte` = `375,48 MiB`) nằm gọn trong khoảng `300 MB – 1 GB` theo yêu cầu. Kết quả dung lượng S3 của 18 biến thể đầu ra (từ [s3_storage_5m_benchmark.csv](../results/s3_storage_5m_benchmark.csv)):
- Nhỏ nhất: `csv_bzip2` (`56,47 MiB`, giảm `84,96%`), `json_bzip2` (`59,97 MiB`, giảm `84,03%`), `parquet_gzip` (`60,80 MiB`, giảm `83,81%`), `parquet_snappy` (`77,49 MiB`, giảm `79,36%`).
- Lớn nhất: `json_none` (`1.186,10 MiB`, phình `215,89%` so với CSV gốc), `avro_none` (`415,26 MiB`), `csv_none` (`370,71 MiB`).
- Do `orders_w3_json_none` có kích thước `1,16 GiB`, giới hạn `BytesScannedCutoffPerQuery` trên Workgroup `benchmark-wg` được nâng từ `1 GiB` lên **`2 GiB`** (`2.147.483.648 byte`) để kiểm chứng được toàn bộ 18 bảng mà vẫn bảo vệ ngân sách.

---

## CHƯƠNG 2. CLOUDWATCH MONITORING, SECURITY AUDIT & CLOUDFORMATION IaC

### 2.1 CloudWatch Monitoring
- Đã tạo Dashboard `BenchmarkDataFormats-24110275-Live` theo dõi `EngineExecutionTime`, `TotalExecutionTime`, `ProcessedBytes` (`AWS/Athena`, Workgroup `benchmark-wg`) và `glue.driver.aggregate.numCompletedTasks`, `elapsedTime` (`Glue`).
- Ghi nhận log group `/aws-glue/jobs/logs-v2` và số liệu thống kê thực tế tại [cloudwatch_monitoring_snapshot.json](../evidence/cloudwatch_monitoring_snapshot.json).

### 2.2 Security Audit & Glue Tags
- Chi tiết rà soát toàn bộ S3, IAM `LabRole`, Glue Tags và Athena Workgroup được trình bày tại [SECURITY_AUDIT.md](SECURITY_AUDIT.md).

### 2.3 CloudFormation IaC (`benchmark-formats-iac-w3`)
- Template [benchmark-stack.json](../infrastructure/benchmark-stack.json) khai báo 6 tài nguyên chuẩn hóa (`RawDataBucket`, `ProcessedDataBucket`, `AthenaResultsBucket`, `GlueBenchmarkDatabase`, `AthenaBenchmarkWorkgroup`, `BenchmarkMonitoringDashboard`) kèm `Parameters` và `Outputs`.
- Kết quả triển khai thực tế stack `benchmark-formats-iac-w3` đạt **`CREATE_COMPLETE`** (chi tiết tại [cloudformation_iac_snapshot.json](../evidence/cloudformation_iac_snapshot.json)).

---

## CHƯƠNG 3. KẾT QUẢ THỬ NGHIỆM BỘ 8 TRUY VẤN BENCHMARK (5M DÒNG)

Bảng dưới đây đối chiếu 4 câu truy vấn tiêu biểu giữa các định dạng từ [athena_8queries_trial.csv](../results/athena_8queries_trial.csv):

| Truy vấn | `CSV (None)` | `CSV (GZIP)` | `JSON (GZIP)` | `Avro (Snappy)` | `ORC (Snappy)` | `Parquet (Snappy)` | `Parquet (Snappy + Part)` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Q1_Full_Count` | `890 ms` / `370,71 MiB` | `1.416 ms` / `95,08 MiB` | `1.768 ms` / `120,06 MiB` | `1.041 ms` / `165,66 MiB` | `678 ms` / `0,06 MiB` | `572 ms` / **`0 MiB`** | `977 ms` / **`0 MiB`** |
| `Q2_Single_Col_Sum` | `883 ms` / `370,71 MiB` | `1.792 ms` / `95,08 MiB` | `4.638 ms` / `120,06 MiB` | `1.441 ms` / `165,66 MiB` | `903 ms` / `23,60 MiB` | `914 ms` / `23,55 MiB` | `1.222 ms` / `23,55 MiB` |
| `Q4_Filter_Category` | `892 ms` / `370,71 MiB` | `1.871 ms` / `95,08 MiB` | `5.418 ms` / `120,06 MiB` | `1.110 ms` / `165,66 MiB` | `1.030 ms` / `25,74 MiB` | **`591 ms`** / **`13,34 MiB`** | `1.092 ms` / `16,65 MiB` |
| `Q5_Partition_Month` | `1.093 ms` / `370,71 MiB` | `2.118 ms` / `95,08 MiB` | `5.098 ms` / `120,06 MiB` | `1.073 ms` / `165,65 MiB` | `847 ms` / `33,36 MiB` | `711 ms` / `28,38 MiB` | `807 ms` / **`1,04 MiB`** |

![Dung lượng quét 8 truy vấn thử nghiệm Tuần 3](../results/charts/01_w3_trial_data_scanned_8q.png)

*Hình 3.1. Dung lượng dữ liệu quét (MiB) của 8 truy vấn thử nghiệm trên 7 biến thể định dạng (5.000.000 dòng).*

![Thời gian thực thi 8 truy vấn thử nghiệm Tuần 3](../results/charts/02_w3_trial_exec_time_8q.png)

*Hình 3.2. Thời gian xử lý engine (ms) của 8 truy vấn thử nghiệm trên 7 biến thể định dạng (5.000.000 dòng).*

---

## CHƯƠNG 4. KẾT LUẬN VÀ KẾ HOẠCH TUẦN 4

Tuần 3 đã xử lý triệt để toàn bộ 4 góp ý của giảng viên: dữ liệu đạt khung `375,48 MiB`, bổ sung đầy đủ minh chứng Glue Tags, ghi nhận worklog chi tiết theo 4 phiên (`8,5 giờ`), hoàn thành CloudWatch Dashboard, Security Audit, CloudFormation (`CREATE_COMPLETE`) và chạy thử nghiệm 56 lượt truy vấn benchmark.

**Kế hoạch Tuần 4 (25/12/2026 – 01/01/2027):** Chạy benchmark chính thức nhiều lượt lặp lại trên toàn bộ 18 biến thể (đo cả kịch bản file nhỏ vs file gộp, tính trung bình/độ lệch chuẩn), tổng hợp chi phí AWS Cost Explorer, viết khuyến nghị lựa chọn định dạng, dọn dẹp tài nguyên IaC/test và quay video demo ≤ 10 phút.
