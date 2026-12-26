# Đo lường hiệu năng định dạng dữ liệu (CSV, JSON, Parquet, ORC, Avro) và nén trên AWS

Đồ án thực hành học phần **Điện toán đám mây**: xây dựng hệ thống chuyển đổi một tập dữ liệu chung (≤ 10 GB) sang 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) với tối thiểu 3 kiểu nén và các phương án phân vùng (partitioning), lưu trữ trên Amazon S3, quản lý lược đồ bằng AWS Glue Data Catalog và đo lường thời gian thực thi, dung lượng quét cùng chi phí truy vấn trên Amazon Athena.

Đề tài thuộc nhóm **Data & Analytics** (`Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression`), triển khai thực tế trên **AWS Academy Learner Lab** tại vùng `us-east-1` (`Account ID: 246409002077`) sử dụng IAM `LabRole`. Hồ sơ được tổ chức theo 4 tuần từ thiết kế kiến trúc, dựng hạ tầng nền tảng, đo baseline CSV, chuyển đổi dữ liệu bằng Glue ETL, đến thực thi bộ ≥ 8 truy vấn benchmark và tổng hợp khuyến nghị.

**Cập nhật ngày 21/12/2026 (Tuần 4 — Hoàn tất Phase 1): xác thực `aws glue get-job-run` `402s`, thu thập CloudWatch `Datapoints` thật (`6` điểm `EngineExecutionTime`, `6` điểm `ProcessedBytes`), chạy benchmark chính thức `312` truy vấn Athena (`192` 8Q×3reps + `30` codec sweep + `90` small vs compacted), thống kê Cost Explorer (`0,3661 USD` đã ghi nhận) và xóa stack test `benchmark-formats-iac-w3` (`DELETE_COMPLETE`).** [Báo cáo tổng kết toàn đồ án](docs/FINAL_PROJECT_REPORT.md) · [Hồ sơ Tuần 4](tuan_4/README.md).

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Điện toán đám mây (Cloud Computing) – Đợt 2, năm học 2026–2027 |
| Lớp | 261CLCO332779_04 |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Trần Hữu Lộc (`24110275` – Trưởng nhóm) |
| Nhóm đề tài | Data & Analytics |
| Phạm vi dữ liệu | Tập dữ liệu chuẩn ≤ 10 GB; ≥ 5 định dạng × 3 kiểu nén; ≥ 8 truy vấn benchmark |
| Dịch vụ AWS | Amazon S3, AWS Glue (Crawler, Data Catalog, ETL), Amazon Athena (Workgroup) |
| Môi trường thực hành | AWS Academy Learner Lab tại vùng `us-east-1` (`Account 246409002077`), dùng IAM `LabRole` có sẵn |

## Kết quả nổi bật và lộ trình 4 tuần

| Nội dung | Kết quả và phạm vi đã kiểm chứng | Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1:** Hạ tầng nền tảng & Baseline CSV | Tạo 3 S3 buckets (BPA 4 cờ, `AES256`, 4 Tags), Glue DB `benchmark_formats_db`, Athena Workgroup `benchmark-wg` (`BytesScannedCutoffPerQuery = 1.073.741.824 byte`); chạy **5/5 truy vấn Athena `SUCCEEDED`** trên `50.000` bản ghi (`3.832.196 byte`/query); lưu 6 ảnh Console, 6 CSV và 4 biểu đồ PNG | [Hồ sơ Tuần 1](tuan_1/README.md) · [Metrics CSV](tuan_1/results/athena_baseline/query_metrics.csv) · [Minh chứng](tuan_1/evidence/) |
| **Tuần 2:** Glue ETL & chuyển đổi dữ liệu | Nạp `2.000.000` dòng (`149,39 MiB` CSV), chạy Glue Crawler và Glue ETL (`G.1X`, 2 workers, `212s` `SUCCEEDED`) sinh 15 tổ hợp 5×3 + 3 bảng phân vùng; **18/18 bảng `SUCCEEDED`** trên Athena; Parquet giảm **79–84%** dung lượng S3 | [Hồ sơ Tuần 2](tuan_2/README.md) · [Dung lượng S3](tuan_2/results/s3_storage_benchmark.csv) · [Kiểm chứng Athena](tuan_2/results/athena_week2_validation.csv) |
| **Tuần 3:** Mở rộng 5M, Giám sát, Bảo mật & IaC | Nạp `5.000.000` dòng (`375,48 MiB` CSV), chạy Glue ETL (`402s` `SUCCEEDED`), kiểm chứng `18/18` bảng; dựng CloudWatch Dashboard, Security Audit, CloudFormation (`CREATE_COMPLETE`) và chạy thử **56 lượt** (8 câu SQL); `Parquet + Partition` giảm **99,72%** dung lượng quét (`1,04 MiB`) | [Hồ sơ Tuần 3](tuan_3/README.md) · [Thử nghiệm 8Q](tuan_3/results/athena_8queries_trial.csv) · [CloudFormation](tuan_3/infrastructure/benchmark-stack.json) |
| **Tuần 4:** Benchmark chính thức, Small vs Compacted, Chi phí & Dọn dẹp | Xác thực `402s` ETL, CloudWatch `Datapoints` thật, **312 truy vấn** chính thức (Mean/StdDev), `compacted_2` giảm **49,95%** byte quét ở `Q4`, Cost Explorer **`0,3661 USD`**, xóa stack test (`DELETE_COMPLETE`) | [Hồ sơ Tuần 4](tuan_4/README.md) · [Tổng kết](docs/FINAL_PROJECT_REPORT.md) · [Cost Report](tuan_4/docs/COST_REPORT.md) |

## Điều hướng nhanh

| Nội dung | Tài liệu hoặc dữ liệu |
| --- | --- |
| Hồ sơ Tuần 1 | [Trang Tuần 1](tuan_1/README.md) · [Markdown](tuan_1/docs/FINAL_REPORT.md) · [PDF](tuan_1/docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.pdf) · [Word](tuan_1/docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.docx) · [Excel](tuan_1/docs/Bao_cao_tuan_1_Du_lieu_Athena_24110275.xlsx) |
| Hồ sơ Tuần 2 | [Trang Tuần 2](tuan_2/README.md) · [Markdown](tuan_2/docs/FINAL_REPORT.md) · [PDF](tuan_2/docs/Bao_cao_Tuan_2_24110275.pdf) · [Word](tuan_2/docs/Bao_cao_Tuan_2_24110275.docx) · [Excel](tuan_2/docs/Du_lieu_phan_tich_Tuan_2_24110275.xlsx) · [Glue ETL PySpark](tuan_2/glue/convert_formats_job.py) |
| Tổng kết toàn đồ án | [Báo cáo tổng kết Phase 1, khuyến nghị & hướng mở rộng Phase 2–3](docs/FINAL_PROJECT_REPORT.md) |
| Hồ sơ Tuần 4 | [Trang Tuần 4](tuan_4/README.md) · [Báo cáo Tuần 4](tuan_4/docs/FINAL_REPORT.md) · [Cost Report](tuan_4/docs/COST_REPORT.md) · [Cleanup Checklist](tuan_4/docs/SESSION_CHECKLIST.md) |
| CSV và biểu đồ Tuần 4 | [Official 8Q×3reps](tuan_4/results/athena_official_8q_3reps_summary.csv) · [Codec Sweep](tuan_4/results/athena_compression_sweep_summary.csv) · [Small vs Compacted](tuan_4/results/athena_small_vs_compacted_summary.csv) · [5 biểu đồ PNG](tuan_4/results/charts/) |
| Hồ sơ Tuần 3 | [Trang Tuần 3](tuan_3/README.md) · [Báo cáo kỹ thuật Tuần 3](tuan_3/docs/FINAL_REPORT.md) · [Security Audit](tuan_3/docs/SECURITY_AUDIT.md) · [CloudFormation IaC](tuan_3/infrastructure/benchmark-stack.json) |
| CSV và biểu đồ Tuần 3 | [Dung lượng S3 (5M dòng)](tuan_3/results/s3_storage_5m_benchmark.csv) · [Thử nghiệm 8 truy vấn](tuan_3/results/athena_8queries_trial.csv) · [2 biểu đồ PNG](tuan_3/results/charts/) |
| CSV và biểu đồ Tuần 2 | [Dung lượng S3 (18 biến thể)](tuan_2/results/s3_storage_benchmark.csv) · [Kiểm chứng Athena](tuan_2/results/athena_week2_validation.csv) · [3 biểu đồ PNG](tuan_2/results/charts/) |
| CSV và biểu đồ Tuần 1 | [6 tệp CSV kết quả và metrics Athena](tuan_1/results/athena_baseline/) · [4 biểu đồ PNG](tuan_1/results/charts/) |
| Minh chứng AWS Console & CLI | [Tuần 1](tuan_1/evidence/) · [Tuần 2](tuan_2/evidence/) · [Tuần 3](tuan_3/evidence/) · [Tuần 4 (`402s`, `Datapoints`, `Cost`, `Cleanup`)](tuan_4/evidence/) |
| Phân công và thời gian | [Tổng hợp 37,50 giờ (Tuần 1–4)](worklog.csv) · [Tuần 3 (8,50h)](tuan_3/docs/WORKLOG.md) · [Tuần 4 (9,50h)](tuan_4/docs/WORKLOG.md) |
| Kiến trúc và mã nguồn | [Sơ đồ và giải thích kiến trúc](docs/architecture.md) · [Sơ đồ PNG](docs/architecture.png) · [Scripts PowerShell/Python](tuan_1/scripts/) · [DDL & SQL Athena](tuan_1/athena/) |

[Mục tiêu và phạm vi](#mục-tiêu-và-phạm-vi) · [Luồng xử lý](#luồng-xử-lý-dữ-liệu) · [Mô hình dữ liệu](#mô-hình-dữ-liệu-và-phương-pháp) · [Kết quả Tuần 1](#kết-quả-tuần-1) · [Kết quả Tuần 2](#kết-quả-tuần-2) · [Kết quả Tuần 3](#kết-quả-tuần-3) · [Kết quả Tuần 4](#kết-quả-tuần-4) · [Cài đặt và kiểm tra](#cài-đặt-và-kiểm-tra)

## Mục tiêu và phạm vi

Dự án xây dựng quy trình thực nghiệm định lượng trên AWS để đo lường hiệu năng truy vấn và chi phí lưu trữ giữa các định dạng dữ liệu:

- Chuẩn hóa một tập dữ liệu giao dịch thương mại điện tử (≤ 10 GB) lưu trên **Amazon S3 Raw Bucket** (`benchmark-raw-24110275`).
- Dùng **AWS Glue Data Catalog** và **Glue ETL Jobs** (PySpark) để chuyển đổi sang ít nhất **5 định dạng** (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) kết hợp tối thiểu **3 kiểu nén** và tùy chọn **partitioning** lưu tại **S3 Processed Bucket** (`benchmark-processed-24110275`).
- Dùng **Amazon Athena** thông qua Workgroup có giới hạn scan-size (`benchmark-wg`, `BytesScannedCutoffPerQuery = 1 GiB`) thực thi bộ truy vấn SQL chuẩn, thu thập `EngineExecutionTimeInMillis`, `TotalExecutionTimeInMillis` và `DataScannedInBytes`.
- Tổng hợp kết quả CSV, biểu đồ so sánh và bảng khuyến nghị lựa chọn định dạng tối ưu theo kịch bản truy vấn.

## Luồng xử lý dữ liệu

![Sơ đồ kiến trúc hệ thống Benchmarking Data Formats trên AWS](docs/architecture.png)

*Hình 1. Sơ đồ thiết kế luồng lưu trữ, chuyển đổi, quản lý lược đồ và đo lường hiệu năng truy vấn trên AWS. [Giải thích kiến trúc](docs/architecture.md).*

| Bước | Thành phần | Trách nhiệm và đầu ra |
| --- | --- | --- |
| 1 | Tập dữ liệu gốc (≤ 10 GB) | Dữ liệu đơn hàng thương mại điện tử (12 cột, gồm khóa phân vùng `order_year`, `order_month`) dùng chung cho mọi phép thử. |
| 2 | Amazon S3 (Raw Bucket) | Lưu trữ dữ liệu thô tại `benchmark-raw-24110275`, bật Block Public Access (4 cờ), mã hóa `AES256` và gắn 4 tags (`Project`, `Owner`, `Environment`, `Week`). |
| 3 | AWS Glue ETL Jobs | Đọc dữ liệu từ S3 Raw bằng PySpark (`G.1X`, `LabRole`, `Max Concurrency = 1`) và chuyển đổi sang `CSV`, `JSON`, `Parquet`, `ORC`, `Avro` kết hợp các kiểu nén và partitioning (Tuần 2). |
| 4 | Amazon S3 (Processed Bucket) | Lưu dữ liệu đã chuyển đổi tại `benchmark-processed-24110275` theo cấu trúc `<format>/<compression>/<partition_mode>/`. |
| 5 | AWS Glue Data Catalog | Quản lý metadata các bảng gốc (`raw_orders_baseline`) và các bảng benchmark trong database `benchmark_formats_db`. |
| 6 | Amazon Athena (Workgroup) | Thực thi truy vấn SQL qua Workgroup `benchmark-wg` (bật `EnforceWorkGroupConfiguration` và giới hạn `BytesScannedCutoffPerQuery = 1 GiB`). |
| 7 | Amazon S3 (Results Bucket) | Lưu toàn bộ kết quả truy vấn CSV và metadata thực thi tại `benchmark-athena-results-24110275/queries/`. |
| 8 | Giám sát & Phân tích | Thu thập `EngineExecutionTimeInMillis`, `DataScannedInBytes`, dung lượng S3, CloudWatch Metrics và tổng hợp biểu đồ khuyến nghị. |

### Một số quyết định thiết kế

- **Cố định tập dữ liệu đầu vào:** toàn bộ 5 định dạng và 3 kiểu nén đều được sinh ra từ cùng một tập dữ liệu gốc có cấu trúc 12 cột hỗn hợp (`BIGINT`, `INT`, `DOUBLE`, `STRING`) để đảm bảo phép so sánh công bằng.
- **Đo baseline CSV ngay từ Tuần 1:** kết quả Tuần 1 cho thấy cả 5 truy vấn trên định dạng CSV không nén đều phải quét đủ `3.832.196 byte` (100% dung lượng tệp) dù chỉ chọn 1–4 cột, làm mốc đối chứng định lượng cho định dạng hướng cột (`Parquet`, `ORC`) ở Tuần 2–4.
- **Tách riêng 3 S3 Buckets:** tách biệt dữ liệu gốc (`raw`), dữ liệu thử nghiệm (`processed`) và kết quả truy vấn (`athena-results`) giúp kiểm soát dung lượng và dọn dẹp tài nguyên dễ dàng cuối kỳ.
- **Áp đặt giới hạn quét trên Athena Workgroup:** bật `EnforceWorkGroupConfiguration` (`Override client side settings`) với `BytesScannedCutoffPerQuery = 1.073.741.824` byte (1 GiB) để tránh truy vấn quét nhầm gây tốn budget trên AWS Learner Lab.
- **Tuân thủ ràng buộc AWS Learner Lab:** mọi dịch vụ triển khai tại `us-east-1`, sử dụng `LabRole` có sẵn, gắn đầy đủ 4 tags (`Project`, `Owner`, `Environment`, `Week`), chạy Glue Job tuần tự (`Max Concurrency = 1`).

### Các cấu hình chính và lý do lựa chọn

| Cấu hình trong dự án | Giá trị hoặc cách tổ chức | Mục đích |
| --- | --- | --- |
| Region | `us-east-1` | Vùng mặc định được hỗ trợ đầy đủ trên AWS Learner Lab |
| IAM Role | `arn:aws:iam::246409002077:role/LabRole` | Tuân thủ quy định không tự tạo IAM User/Role mới trong Learner Lab |
| Tags chuẩn hóa | `Project=BenchmarkDataFormats`, `Owner=24110275`, `Environment=LearnerLab`, `Week=Week1` | Truy vết tài nguyên, thống kê chi phí và dọn dẹp cuối phiên |
| Athena Workgroup | `benchmark-wg`, `BytesScannedCutoffPerQuery = 1073741824` (1 GiB) | Kiểm soát chi phí truy vấn Athena, ngăn quét dữ liệu vượt ngưỡng |
| S3 Security | Block Public Access (`true` cả 4 cờ) + Default Encryption `AES256` | Bảo mật dữ liệu lưu trữ theo chuẩn best practice |
| Lưu trữ đầu ra | `s3://benchmark-processed-24110275/<format>/<compression>/` | Tách biệt rõ từng tổ hợp định dạng và kiểu nén để Glue Crawler nhận diện chính xác |

## Mô hình dữ liệu và phương pháp

### Lược đồ tập dữ liệu giao dịch (`raw_orders_baseline`)

Tập dữ liệu gốc gồm **12 cột** hỗn hợp đại diện cho dữ liệu giao dịch bán lẻ, cho phép kiểm thử đầy đủ truy vấn lọc theo chuỗi (`category`, `region`), tổng hợp số (`quantity`, `total_amount`) và phân vùng theo thời gian (`order_year`, `order_month`).

| Nhóm trường | Tên cột | Kiểu dữ liệu Athena | Mục đích trong benchmark |
| --- | --- | --- | --- |
| Định danh | `order_id` | `BIGINT` | Đếm bản ghi (`COUNT`), kiểm tra toàn vẹn dòng |
| Thời gian & Phân vùng | `order_date`, `order_year`, `order_month` | `STRING`, `INT`, `INT` | Lọc khoảng thời gian và làm khóa phân vùng (Partition Keys) ở Tuần 2 |
| Phân loại | `region`, `category`, `payment_method`, `customer_tier` | `STRING` | Thực hiện `GROUP BY`, `WHERE`, kiểm tra khả năng nén từ điển (Dictionary Encoding) |
| Định lượng | `quantity`, `unit_price`, `discount_rate`, `total_amount` | `INT`, `DOUBLE` | Thực hiện các phép tính `SUM`, `AVG`, `ROUND` và kiểm chứng Column Pruning |

Chi tiết DDL xem tại [create_baseline_table.sql](tuan_1/athena/create_baseline_table.sql) và bộ truy vấn mẫu tại [baseline_queries.sql](tuan_1/athena/baseline_queries.sql).

### Ma trận định dạng và kiểu nén mục tiêu

| Định dạng | Nhóm lưu trữ | Kiểu nén thử nghiệm | Đặc trưng cần kiểm chứng |
| --- | --- | --- | --- |
| `CSV` | Row-based (Text) | `NONE`, `GZIP`, `BZIP2` | Quét toàn bộ cột; so sánh tính splittable giữa `NONE`/`BZIP2` và `GZIP` |
| `JSON` | Row-based (Text) | `NONE`, `GZIP`, `SNAPPY` | Chi phí parse JSON so với CSV; hiệu quả nén văn bản |
| `Parquet` | Columnar (Binary) | `NONE`, `GZIP`, `SNAPPY` | Column pruning & predicate pushdown giảm `DataScannedInBytes` |
| `ORC` | Columnar (Binary) | `NONE`, `ZLIB`, `SNAPPY` | Đối chiếu tỷ lệ nén và thời gian xử lý trực tiếp với Parquet |
| `Avro` | Row-based (Binary) | `NONE`, `DEFLATE`, `SNAPPY` | Định dạng nhị phân hướng dòng hỗ trợ schema evolution |

## Kết quả Tuần 1

Trong Tuần 1 (`06/12/2026`), hệ thống đã khởi tạo hoàn chỉnh hạ tầng nền tảng tại `us-east-1` (`Account 246409002077`) và chạy phép đo baseline trên tệp `orders_baseline_50k.csv` (**50.000 đơn hàng**, **176.046 sản phẩm**, tổng doanh thu **25.610.043,38 USD**, kích thước **3.832.196 byte**).

| Tên truy vấn | `QueryExecutionId` | Trạng thái | Engine Time (ms) | Total Time (ms) | Data Scanned (byte) |
| --- | --- | --- | ---: | ---: | ---: |
| `q1_summary` | `6918461e-bd7a-4003-916e-70cbd1cf30b8` | `SUCCEEDED` | 737 | 915 | 3.832.196 |
| `q2_by_category` | `ba7c4654-ea96-4467-ba67-c0f8c058cf5d` | `SUCCEEDED` | 570 | 742 | 3.832.196 |
| `q3_by_region` | `fbf71a8d-d9c6-4ebe-81ce-57894a890e8b` | `SUCCEEDED` | 611 | 803 | 3.832.196 |
| `q4_by_payment_tier` | `f0aba364-35de-415d-8e83-f6e7cc22c43b` | `SUCCEEDED` | 504 | 688 | 3.832.196 |
| `q5_monthly_trend` | `0ee36c01-2558-4f5f-9a2b-286f398864b1` | `SUCCEEDED` | 524 | 685 | 3.832.196 |

![Hiệu năng và dung lượng quét 5 truy vấn Athena Tuần 1](tuan_1/results/charts/04_athena_baseline_metrics.png)

*Hình 2. Thời gian thực thi engine và dung lượng quét của 5 truy vấn baseline trên định dạng CSV không nén.*

Cả 5 truy vấn trên định dạng CSV không nén đều phải quét đúng **3.832.196 byte** (100% tệp gốc). Chi tiết 6 tệp CSV kết quả và 4 biểu đồ xem tại [Hồ sơ Tuần 1](tuan_1/README.md).

## Kết quả Tuần 2

Trong Tuần 2 (`14/12/2026`), hệ thống đã mở rộng tập dữ liệu lên **2.000.000 đơn hàng** (`156.646.758 byte` ≈ 149,39 MiB CSV), chạy Glue Crawler (`benchmark-raw-v2-crawler`) và thực thi Glue ETL Job (`benchmark-convert-formats-job`, `G.1X`, 2 workers, `212 giây` `SUCCEEDED`) sinh ra **15 tổ hợp 5 định dạng × 3 kiểu nén** và **3 biến thể có phân vùng** (`order_year`, `order_month`). Toàn bộ **18/18 bảng** trên Athena (`benchmark-wg`) đều đạt `SUCCEEDED` với đủ `2.000.000` bản ghi.

| Định dạng | Không nén (`none`) | Nén nhanh (`snappy`/`gzip`) | Nén chặt (`gzip`/`bzip2`/`zlib`/`deflate`) | Athena `COUNT(*)` (`none` / `snappy`) |
| --- | ---: | ---: | ---: | --- |
| **CSV** | 147,48 MiB | 37,48 MiB (`gzip`) | 22,18 MiB (`bzip2`) | 154.649.648 byte (`none`) / 39.295.901 byte (`gzip`) |
| **JSON** | 473,64 MiB | 47,47 MiB (`gzip`) | 23,56 MiB (`bzip2`) | 496.656.625 byte (`none`) / 49.779.341 byte (`gzip`) |
| **Parquet** | 44,04 MiB | 31,36 MiB (`snappy`) | 24,22 MiB (`gzip`) | **0 byte** (đọc từ metadata footer) |
| **ORC** | 65,39 MiB | 38,99 MiB (`snappy`) | 28,64 MiB (`zlib`) | 67.072 byte (`none`) / 66.745 byte (`snappy`) |
| **Avro** | 165,33 MiB | 65,74 MiB (`snappy`) | 43,33 MiB (`deflate`) | 173.664.631 byte (`none`) / 68.979.858 byte (`snappy`) |

![Dung lượng lưu trữ S3 theo định dạng và kiểu nén Tuần 2](tuan_2/results/charts/01_s3_storage_size_by_format.png)

*Hình 3. Dung lượng lưu trữ trên Amazon S3 của 15 biến thể không phân vùng (2.000.000 bản ghi).*

Chi tiết bảng đo 18 biến thể và 3 biểu đồ xem tại [Hồ sơ Tuần 2](tuan_2/README.md).

## Kết quả Tuần 3

Trong Tuần 3 (`19/12/2026`), dữ liệu được mở rộng lên **5.000.000 dòng** (`393.718.879 byte` = `375,48 MiB` CSV, nằm trong khung `300 MB – 1 GB`), chạy Glue ETL `5M` (`402 giây` `SUCCEEDED`), hoàn tất CloudWatch Dashboard (`BenchmarkDataFormats-24110275-Live`), Security Audit, CloudFormation stack `benchmark-formats-iac-w3` (`CREATE_COMPLETE`) và thử nghiệm **8 truy vấn chuẩn** trên 7 biến thể (`56/56` `SUCCEEDED`).

| Truy vấn tiêu biểu | `CSV (None)` | `JSON (GZIP)` | `Avro (Snappy)` | `ORC (Snappy)` | `Parquet (Snappy)` | `Parquet (Snappy + Part)` |
| --- | --- | --- | --- | --- | --- | --- |
| `Q1_Full_Count` | `890 ms` / `370,71 MiB` | `1.768 ms` / `120,06 MiB` | `1.041 ms` / `165,66 MiB` | `678 ms` / `0,06 MiB` | `572 ms` / **`0 MiB`** | `977 ms` / **`0 MiB`** |
| `Q2_Single_Col_Sum` | `883 ms` / `370,71 MiB` | `4.638 ms` / `120,06 MiB` | `1.441 ms` / `165,66 MiB` | `903 ms` / `23,60 MiB` | `914 ms` / `23,55 MiB` | `1.222 ms` / `23,55 MiB` |
| `Q4_Filter_Category_Pushdown` | `892 ms` / `370,71 MiB` | `5.418 ms` / `120,06 MiB` | `1.110 ms` / `165,66 MiB` | `1.030 ms` / `25,74 MiB` | **`591 ms`** / **`13,34 MiB`** | `1.092 ms` / `16,65 MiB` |
| `Q5_Partition_Month_Filter` | `1.093 ms` / `370,71 MiB` | `5.098 ms` / `120,06 MiB` | `1.073 ms` / `165,65 MiB` | `847 ms` / `33,36 MiB` | `711 ms` / `28,38 MiB` | `807 ms` / **`1,04 MiB`** |

![Dung lượng quét 8 truy vấn thử nghiệm Tuần 3](tuan_3/results/charts/01_w3_trial_data_scanned_8q.png)

*Hình 4. Dung lượng dữ liệu quét (MiB) trên 8 truy vấn thử nghiệm Tuần 3 (5.000.000 bản ghi).*

Chi tiết báo cáo, Security Audit, CloudFormation và nhật ký theo 4 phiên xem tại [Hồ sơ Tuần 3](tuan_3/README.md).

## Kết quả Tuần 4

Trong Tuần 4 (`21/12/2026`), nhóm đã hoàn tất benchmark chính thức **312 truy vấn Athena** (`192` 8Q×3reps + `30` quét codec nén + `90` small vs compacted), xác thực trực tiếp `aws glue get-job-run` `402 giây`, thu thập CloudWatch `Datapoints` thật, báo cáo chi phí AWS Cost Explorer (**`0,3661 USD`** đã ghi nhận, ước tính lũy kế `~0,52 USD` / `50,00 USD`) và xóa stack test `benchmark-formats-iac-w3` (`DELETE_COMPLETE`).

- **`Parquet (GZIP)`** tối ưu chi phí nhất cho truy vấn không lọc phân vùng: `Q4` đạt **`641 ms`**, **`12,57 MiB`**, **`0,0599 USD / 1.000 truy vấn`** (rẻ hơn `CSV None` **29,5 lần**).
- **`JSON (BZIP2)`** chậm nhất do chi phí giải nén CPU cao (`25.389 ms` ở `Q4`, chậm hơn `Parquet` **39,6 lần**).
- **Small vs Compacted (`file_size`):** chia `200` file nhỏ làm phình dung lượng S3 **`+18,2%`** và tăng gấp đôi byte quét ở `Q4` (`25,37 MiB` so với **`12,70 MiB`** của `compacted_2`).

![So sánh hiệu năng Small vs Compacted](tuan_4/results/charts/04_small_vs_compacted_parquet.png)

*Hình 5. Tổng thời gian thực thi và Query Planning Time giữa `small_200`, `medium_16` và `compacted_2` (Parquet Snappy, 5 lượt lặp).*

Chi tiết khuyến nghị và lộ trình Phase 2–3 xem tại [Báo cáo tổng kết toàn đồ án](docs/FINAL_PROJECT_REPORT.md) và [Hồ sơ Tuần 4](tuan_4/README.md).

## Cài đặt và kiểm tra

Yêu cầu: AWS CLI v2 (`aws --version`), Python 3 (`pandas`, `matplotlib`) và thông tin xác thực AWS Learner Lab (`us-east-1`).

```powershell
# 1. Khởi tạo 3 S3 buckets (BPA, AES256, Tags)
.\tuan_1\scripts\01_setup_s3.ps1

# 2. Khởi tạo Glue Database và Athena Workgroup (scan-size limit 1 GiB)
.\tuan_1\scripts\02_setup_glue_athena.ps1

# 3. Kiểm tra tài nguyên và xuất snapshot CLI
.\tuan_1\scripts\03_verify_foundation.ps1

# 4. Nạp tập dữ liệu baseline 50.000 dòng, chạy 5 truy vấn Athena và vẽ biểu đồ
python .\tuan_1\scripts\05_run_week1_baseline.py
```

## Kết luận toàn đồ án

Sau 4 tuần (**37,50 giờ công xác nhận**), Phase 1 đã hoàn chỉnh trọn vẹn từ kiến trúc, hạ tầng bảo mật (S3 BPA/AES256, `LabRole`, 4 tags), tự động hóa IaC (CloudFormation), giám sát CloudWatch (`Datapoints` thật), đến thực nghiệm định lượng `> 380` truy vấn Athena trên tập `5.000.000` dòng (`375,48 MiB`). Chi phí toàn khóa dưới **1,1%** quỹ `50,00 USD` của AWS Learner Lab.

## Tài liệu chi tiết

- [Báo cáo tổng kết toàn đồ án (Phase 1 & lộ trình Phase 2–3)](docs/FINAL_PROJECT_REPORT.md)
- [Hồ sơ và kết quả Tuần 4](tuan_4/README.md) · [Cost Report](tuan_4/docs/COST_REPORT.md) · [Cleanup Checklist](tuan_4/docs/SESSION_CHECKLIST.md)
- [Hồ sơ và kết quả Tuần 3](tuan_3/README.md) · [Báo cáo kỹ thuật Tuần 3](tuan_3/docs/FINAL_REPORT.md) · [Security Audit](tuan_3/docs/SECURITY_AUDIT.md) · [CloudFormation IaC](tuan_3/infrastructure/benchmark-stack.json)
- [Hồ sơ và kết quả Tuần 2](tuan_2/README.md) · [PDF](tuan_2/docs/Bao_cao_Tuan_2_24110275.pdf) · [Word](tuan_2/docs/Bao_cao_Tuan_2_24110275.docx) · [Excel](tuan_2/docs/Du_lieu_phan_tich_Tuan_2_24110275.xlsx) · [Báo cáo kỹ thuật Tuần 2](tuan_2/docs/FINAL_REPORT.md) · [Glue ETL PySpark](tuan_2/glue/convert_formats_job.py)
- [Hồ sơ và kết quả Tuần 1](tuan_1/README.md) · [PDF](tuan_1/docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.pdf) · [Word](tuan_1/docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.docx) · [Excel](tuan_1/docs/Bao_cao_tuan_1_Du_lieu_Athena_24110275.xlsx)
- [Báo cáo kỹ thuật Tuần 1](tuan_1/docs/FINAL_REPORT.md)
- [Nhật ký công việc Tuần 1 (9,5 giờ)](tuan_1/docs/WORKLOG.md) · [CSV](tuan_1/worklog.csv)
- [Kiến trúc hệ thống](docs/architecture.md) · [Sơ đồ kiến trúc PNG](docs/architecture.png)
- [Script dựng hạ tầng và chạy baseline Tuần 1](tuan_1/scripts/)
- [DDL và truy vấn SQL baseline Tuần 1](tuan_1/athena/)
- [Kết quả CSV và biểu đồ Tuần 1](tuan_1/results/)
- [6 ảnh chụp AWS Console & snapshot xác thực CLI Tuần 1](tuan_1/evidence/)
- [Commit bổ sung ảnh chụp AWS Console — 6b2b643](https://github.com/thl1405/BenchmarkAWS_FinalTerm/commit/6b2b643) — `docs(week1): update Athena workgroup screenshot to show 1 GB data scanned limit`

Repository công khai: [thl1405/BenchmarkAWS_FinalTerm](https://github.com/thl1405/BenchmarkAWS_FinalTerm).
