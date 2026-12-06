# Báo cáo tiến độ Tuần 1 — Đo lường hiệu năng định dạng dữ liệu trên AWS

## TÓM TẮT

Báo cáo trình bày kết quả Tuần 1 của đề tài **Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression** (Nhóm: **Data & Analytics**). Hệ thống sử dụng **Amazon S3**, **AWS Glue** (`Data Catalog`, `Crawler`, `ETL`) và **Amazon Athena** (`Workgroup` có giới hạn dung lượng quét) để chuẩn hóa tập dữ liệu chung sang nhiều định dạng, kiểu nén và cấu trúc phân vùng, từ đó đo lường hiệu năng truy vấn và chi phí lưu trữ.

Trong Tuần 1, hạ tầng nền tảng đã được triển khai và kiểm chứng thực tế trên **AWS Academy Learner Lab** (`Account ID: 246409002077`, vùng `us-east-1`, IAM `LabRole`): 3 S3 buckets đều bật Block Public Access, mã hóa mặc định `AES256` và gắn 4 tags (`Project`, `Owner`, `Environment`, `Week`); Glue Data Catalog có database `benchmark_formats_db` và bảng `raw_orders_baseline` (12 cột); Athena Workgroup `benchmark-wg` ở trạng thái `ENABLED` với `EnforceWorkGroupConfiguration = True` và `BytesScannedCutoffPerQuery = 1.073.741.824 byte` (1 GiB). Phép đo baseline trên tệp CSV `50.000` bản ghi (`3.832.196 byte`) ghi nhận cả 5 truy vấn Athena đều đạt `SUCCEEDED`, mỗi truy vấn quét trọn `3.832.196 byte` trong `504–737 ms` thời gian xử lý engine.

Sinh viên thực hiện là **Trần Hữu Lộc (`24110275`)** với tổng thời gian xác nhận Tuần 1 là **9,5 giờ**. Mọi số liệu, mã truy vấn và cấu hình trong báo cáo được trích xuất trực tiếp từ AWS CLI và các tệp CSV kết quả lưu tại kho lưu trữ GitHub.

## LỜI MỞ ĐẦU

Đề tài thuộc nhóm **Data & Analytics** của học phần **Điện toán đám mây (Cloud Computing)**, đợt 2, HK1 năm học 2026–2027, do **ThS. Huỳnh Xuân Phụng** hướng dẫn. Hệ thống được triển khai thực tế trên AWS Learner Lab nhằm đo đạc định lượng tác động của định dạng tệp, thuật toán nén, cách phân vùng và kích thước tệp đến tốc độ truy vấn cũng như chi phí quét dữ liệu trên Amazon Athena.

Mã nguồn và hồ sơ kỹ thuật được quản lý tại kho GitHub: [https://github.com/thl1405/BenchmarkAWS_FinalTerm](https://github.com/thl1405/BenchmarkAWS_FinalTerm). Hồ sơ Tuần 1: [https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1](https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1).

Bố cục báo cáo gồm năm chương: Chương 1 trình bày mục tiêu, ma trận thử nghiệm và kiến trúc hệ thống; Chương 2 ghi nhận tiến độ và thời gian làm việc Tuần 1; Chương 3 phân tích chi tiết cấu hình AWS đã triển khai; Chương 4 trình bày số liệu baseline CSV và biểu đồ; Chương 5 đánh giá mức tiêu thụ tài nguyên, kết luận và kế hoạch Tuần 2.

---

## CHƯƠNG 1. MỤC TIÊU VÀ KIẾN TRÚC HỆ THỐNG

### 1.1 Mục tiêu Tuần 1

1. Nghiên cứu đặc tính lưu trữ và truy vấn của 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) kết hợp tối thiểu 3 kiểu nén và phân vùng trên hệ sinh thái S3 – Glue – Athena.
2. Thiết kế kiến trúc tổng thể, vẽ sơ đồ kiến trúc và xác định bộ chỉ số đo lường (`EngineExecutionTimeInMillis`, `TotalExecutionTimeInMillis`, `DataScannedInBytes`, kích thước object S3).
3. Khởi tạo hạ tầng nền tảng trên AWS Learner Lab (`us-east-1`, `LabRole`), áp dụng đầy đủ chuẩn gắn tag và cấu hình bảo vệ chi phí (giới hạn scan-size trên Athena Workgroup).
4. Thực hiện phép đo baseline ban đầu trên dữ liệu CSV không nén để lấy mốc đối chứng cho Tuần 2–4.

### 1.2 Kiến trúc hệ thống và ma trận thử nghiệm

Sơ đồ kiến trúc được trình bày tại [docs/architecture.png](../../docs/architecture.png) và giải thích chi tiết trong [docs/architecture.md](../../docs/architecture.md). Luồng xử lý gồm hai giai đoạn chính:

- **Giai đoạn chuẩn bị & chuyển đổi (S3 Raw → Glue ETL → S3 Processed → Glue Catalog):** dữ liệu gốc (≤ 10 GB) được đưa vào `benchmark-raw-24110275`, sau đó các Glue PySpark Jobs (`G.1X`, `Max Concurrency = 1`, giả định `LabRole`) chuyển đổi thành 5 định dạng × 3 kiểu nén và lưu vào `benchmark-processed-24110275`.
- **Giai đoạn truy vấn & đo lường (Athena Workgroup → S3 Results → Metrics):** Athena truy vấn các bảng đăng ký trong `benchmark_formats_db` thông qua Workgroup `benchmark-wg` (cưỡng chế giới hạn quét `1 GiB/query`), lưu CSV kết quả tại `benchmark-athena-results-24110275` và ghi nhận thống kê thực thi.

Bảng 1.1. Ma trận 5 định dạng × 3 kiểu nén dự kiến triển khai ở Tuần 2

| Định dạng | Kiến trúc lưu trữ | Hỗ trợ Column Pruning | Hỗ trợ Splittable | Kiểu nén dự kiến |
| --- | --- | --- | --- | --- |
| `CSV` | Row-based (Text) | Không | Có (nếu không nén / BZIP2) | `NONE`, `GZIP`, `BZIP2` |
| `JSON` | Row-based (Text) | Không | Có (nếu NDJSON không nén) | `NONE`, `GZIP`, `SNAPPY` |
| `Parquet` | Columnar (Binary) | Có | Có | `NONE`, `GZIP`, `SNAPPY` |
| `ORC` | Columnar (Binary) | Có | Có | `NONE`, `ZLIB`, `SNAPPY` |
| `Avro` | Row-based (Binary) | Không | Có | `NONE`, `DEFLATE`, `SNAPPY` |

---

## CHƯƠNG 2. TIẾN ĐỘ VÀ THỜI GIAN LÀM VIỆC TUẦN 1

Bảng 2.1. Phân công và thời gian thực hiện Tuần 1

| Sinh viên | MSSV | Vai trò & Nhiệm vụ chính | Giờ Tuần 1 |
| --- | --- | --- | ---: |
| Trần Hữu Lộc | `24110275` | Trưởng nhóm: nghiên cứu dịch vụ, thiết kế kiến trúc, viết script dựng S3/Glue/Athena, chạy baseline Athena, xuất biểu đồ và viết báo cáo | 9,5 |

Tổng thời gian thực hiện là **9,5 giờ** (vượt mức tối thiểu 8 giờ/tuần/sinh viên). Nhật ký chi tiết được lưu tại [WORKLOG.md](WORKLOG.md) và [worklog.csv](../worklog.csv).

---

## CHƯƠNG 3. CẤU HÌNH HẠ TẦNG AWS ĐÃ TRIỂN KHAI

Toàn bộ cấu hình được tạo tự động bằng bộ script PowerShell tại [tuan_1/scripts/](../scripts/) và đối chiếu lại qua AWS CLI tại [aws_foundation_snapshot.json](../evidence/aws_foundation_snapshot.json) vào lúc `2026-12-06 15:55:32 +07:00`.

### 3.1 Thông tin định danh và ràng buộc Learner Lab

- **AWS Account ID:** `246409002077`
- **IAM Assumed Role:** `arn:aws:sts::246409002077:assumed-role/voclabs/user5668065=24110275@student.hcmute.edu.vn`
- **Service Role sử dụng:** `arn:aws:iam::246409002077:role/LabRole` (không tạo IAM User/Role mới)
- **Region:** `us-east-1`

### 3.2 Amazon S3 Buckets

Bảng 3.1. Danh sách 3 S3 buckets đã tạo và kiểm chứng

| Tên Bucket | Vai trò | Bảo mật | Tags áp dụng |
| --- | --- | --- | --- |
| `benchmark-raw-24110275` | Chứa dữ liệu gốc & mẫu baseline (`sample_baseline/csv/`) | BPA (`true` 4 cờ), `AES256` | `Project=BenchmarkDataFormats`, `Owner=24110275`, `Environment=LearnerLab`, `Week=Week1` |
| `benchmark-processed-24110275` | Chứa 5 thư mục đích (`csv/`, `json/`, `parquet/`, `orc/`, `avro/`) | BPA (`true` 4 cờ), `AES256` | `Project=BenchmarkDataFormats`, `Owner=24110275`, `Environment=LearnerLab`, `Week=Week1` |
| `benchmark-athena-results-24110275` | Chứa kết quả truy vấn Athena (`queries/`) | BPA (`true` 4 cờ), `AES256` | `Project=BenchmarkDataFormats`, `Owner=24110275`, `Environment=LearnerLab`, `Week=Week1` |

### 3.3 AWS Glue Data Catalog và Amazon Athena Workgroup

- **Glue Database:** `benchmark_formats_db` (đã gắn 4 tags tương tự S3).
- **Glue Table baseline:** `raw_orders_baseline` (12 cột: `order_id`, `order_date`, `order_year`, `order_month`, `region`, `category`, `payment_method`, `quantity`, `unit_price`, `discount_rate`, `total_amount`, `customer_tier`; định dạng `TEXTFILE`, `skip.header.line.count = 1`).
- **Athena Workgroup:** `benchmark-wg` (`State = ENABLED`, `EnforceWorkGroupConfiguration = True`, `PublishCloudWatchMetricsEnabled = True`, `BytesScannedCutoffPerQuery = 1073741824` byte, `OutputLocation = s3://benchmark-athena-results-24110275/queries/`).

---

## CHƯƠNG 4. KẾT QUẢ BASELINE VÀ BIỂU ĐỒ TUẦN 1

### 4.1 Tập dữ liệu mẫu baseline

Tệp `orders_baseline_50k.csv` gồm **50.000 bản ghi** (`3.832.196 byte`, ETag `0945340f7e2cb49eaf7425e00f59f2ac`), mô phỏng giao dịch bán lẻ trong 12 tháng của năm 2025 trên 5 khu vực và 6 ngành hàng. Tổng doanh thu toàn tập mẫu đạt **25.610.043,38 USD** trên **176.046** sản phẩm bán ra.

### 4.2 Kết quả thực thi 5 truy vấn Athena

Bảng 4.1. Chỉ số thực thi 5 truy vấn Athena baseline trên CSV không nén (Workgroup `benchmark-wg`)

| Tên truy vấn | `QueryExecutionId` | Trạng thái | Engine Time (ms) | Total Time (ms) | Data Scanned (byte) |
| --- | --- | --- | ---: | ---: | ---: |
| `q1_summary` | `6918461e-bd7a-4003-916e-70cbd1cf30b8` | `SUCCEEDED` | 737 | 915 | 3.832.196 |
| `q2_by_category` | `ba7c4654-ea96-4467-ba67-c0f8c058cf5d` | `SUCCEEDED` | 570 | 742 | 3.832.196 |
| `q3_by_region` | `fbf71a8d-d9c6-4ebe-81ce-57894a890e8b` | `SUCCEEDED` | 611 | 803 | 3.832.196 |
| `q4_by_payment_tier` | `f0aba364-35de-415d-8e83-f6e7cc22c43b` | `SUCCEEDED` | 504 | 688 | 3.832.196 |
| `q5_monthly_trend` | `0ee36c01-2558-4f5f-9a2b-286f398864b1` | `SUCCEEDED` | 524 | 685 | 3.832.196 |

**Nhận xét kỹ thuật:** Cả 5 truy vấn (dù chỉ sử dụng 2–4 cột như `q2_by_category` hay `q3_by_region`) đều buộc Athena phải quét đúng **`3.832.196 byte`** (100% tệp CSV gốc). Điều này xác nhận hạn chế cố hữu của định dạng văn bản hướng dòng (row-based) khi không thể bỏ qua các cột không dùng trong câu lệnh `SELECT`.

### 4.3 Biểu đồ minh họa kết quả

![Doanh thu theo ngành hàng](../results/charts/01_revenue_by_category.png)

*Hình 4.1. Doanh thu baseline theo 6 ngành hàng (50.000 đơn).*

![Phân bố đơn hàng theo khu vực](../results/charts/02_orders_by_region.png)

*Hình 4.2. Phân bố số lượng đơn hàng theo 5 khu vực.*

![Xu hướng doanh thu theo tháng](../results/charts/03_monthly_revenue_trend.png)

*Hình 4.3. Xu hướng doanh thu theo 12 tháng năm 2025.*

![Hiệu năng và dung lượng quét của 5 truy vấn Athena](../results/charts/04_athena_baseline_metrics.png)

*Hình 4.4. Thời gian xử lý engine và dung lượng quét của 5 truy vấn baseline CSV.*

---

## CHƯƠNG 5. KIỂM SOÁT CHI PHÍ, KẾT LUẬN VÀ KẾ HOẠCH TUẦN 2

### 5.1 Đại lượng tiêu thụ tài nguyên Tuần 1

Bảng 5.1. Thống kê mức tiêu thụ quan sát được trong Tuần 1

| Dịch vụ | Mức sử dụng quan sát | Ghi chú |
| --- | --- | --- |
| Amazon S3 | 1 tệp dữ liệu baseline (`3.832.196 byte`) + 6 kết quả CSV Athena nhỏ | Nằm xa dưới giới hạn đề bài ≤ 10 GB |
| AWS Glue Data Catalog | 1 database (`benchmark_formats_db`), 1 bảng (`raw_orders_baseline`) | Lưu trữ metadata, chưa chạy Glue ETL DPU |
| Amazon Athena | 1 câu DDL (`0 byte` quét) + 5 truy vấn × `3.832.196 byte` = `19.160.980 byte` (~18,27 MiB) | Workgroup giới hạn tối đa 1 GiB/truy vấn |

### 5.2 Kết luận và kế hoạch Tuần 2

Tuần 1 đã hoàn thành toàn bộ hạng mục theo kế hoạch đề ra: thiết kế kiến trúc, dựng hạ tầng nền tảng thực tế trên AWS Learner Lab có gắn tag và scan-size limit, đồng thời đo được mốc baseline CSV không nén (`3.832.196 byte`/truy vấn).

Trong **Tuần 2 (11/12/2026 – 18/12/2026)**, nhóm sẽ:
1. Mở rộng tập dữ liệu chuẩn lên quy mô lớn hơn (ví dụ 300 MB – 1 GB, đảm bảo ≤ 10 GB) và nạp vào S3 Raw.
2. Cấu hình AWS Glue Crawler quét lược đồ và viết Glue ETL Jobs (`G.1X`, `2 workers`, `Max Concurrency = 1`, `LabRole`) chuyển đổi sang đủ **5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) × 3 kiểu nén**, kèm phân vùng theo `order_year` / `order_month`.
3. Đo và so sánh dung lượng lưu trữ trên S3 giữa 15+ biến thể đầu ra.
