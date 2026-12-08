# Tuần 1: Nền tảng, Kiến trúc và Baseline Athena — Đo lường hiệu năng định dạng dữ liệu trên AWS (Data & Analytics)

Trần Hữu Lộc (`24110275`), học phần Cloud Computing – Đợt 2, HK1 2026–2027. GVHD: ThS. Huỳnh Xuân Phụng.

[Tổng quan dự án](../README.md) · [Kiến trúc hệ thống](../docs/architecture.md) · [Báo cáo kỹ thuật Tuần 1](docs/FINAL_REPORT.md) · [Nhật ký công việc](docs/WORKLOG.md)

## Mục tiêu và phần đã thực hiện

Tuần 1 xác định kiến trúc hệ thống benchmark 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) × 3 kiểu nén, các tiêu chí đo lường (`EngineExecutionTimeInMillis`, `DataScannedInBytes`, dung lượng S3) và khởi tạo thành công hạ tầng nền tảng trên **AWS Learner Lab** (`Account ID: 246409002077`, vùng `us-east-1`, IAM `LabRole`).

Các script nền tảng trong [scripts/](scripts/) đã được thực thi trực tiếp trên AWS để tạo 3 S3 buckets (bật Block Public Access, mã hóa `AES256`, gắn 4 tags), Glue Data Catalog database `benchmark_formats_db` và Athena Workgroup `benchmark-wg` (giới hạn `1.073.741.824` byte/query). Ngoài ra, nhóm đã nạp tập dữ liệu mẫu baseline (`50.000` bản ghi, `3.832.196` byte CSV), đăng ký bảng `raw_orders_baseline` và chạy kiểm chứng 5 truy vấn Athena đầu tiên. [Giải thích kiến trúc và dịch vụ](../docs/architecture.md).

## Phân công và thời gian

| Sinh viên | Phần chính | Phần chung | Giờ Tuần 1 |
| --- | --- | --- | ---: |
| Trần Hữu Lộc (`24110275`) | Nghiên cứu S3/Glue/Athena, thiết kế kiến trúc, dựng hạ tầng AWS, chạy baseline Athena, xuất CSV/biểu đồ & viết báo cáo | Đối chiếu ràng buộc Learner Lab và tổng hợp hồ sơ Tuần 1 | 9,5 |

Tổng **9,5 giờ** đã được sinh viên xác nhận theo tuần (đạt mức tối thiểu ≥ 8 giờ/tuần). [Nhật ký và đầu việc](docs/WORKLOG.md) · [CSV](worklog.csv).

## Ma trận thiết kế thử nghiệm (5 Formats × 3 Compressions)

| Định dạng | Nhóm lưu trữ | Kiểu nén dự kiến | Mục tiêu kiểm chứng |
| --- | --- | --- | --- |
| **CSV** | Row-based (Text) | `NONE`, `GZIP`, `BZIP2` | Baseline dễ đọc, dung lượng lớn, quét toàn bộ cột |
| **JSON** | Row-based (Semi-structured) | `NONE`, `GZIP`, `SNAPPY` | Chi phí parse cao, kiểm tra mức giảm dung lượng khi nén |
| **Parquet** | Columnar | `NONE`, `GZIP`, `SNAPPY` | Column pruning & predicate pushdown tối ưu cho Athena |
| **ORC** | Columnar | `NONE`, `ZLIB`, `SNAPPY` | So sánh tỷ lệ nén và tốc độ quét với Parquet |
| **Avro** | Row-based (Binary) | `NONE`, `DEFLATE`, `SNAPPY` | Định dạng nhị phân hỗ trợ schema evolution |

## Dữ liệu đầu vào và kết quả baseline Tuần 1

Tập mẫu baseline gồm **50.000 đơn hàng** (`3.832.196` byte ≈ 3,65 MiB) định dạng CSV không nén, 12 cột dữ liệu, lưu tại `s3://benchmark-raw-24110275/sample_baseline/csv/orders_baseline_50k.csv`. Tổng giá trị đơn hàng đạt **25.610.043,38 USD** (`176.046` sản phẩm, giá trị trung bình **512,20 USD/đơn**). Nguồn: [q1_summary.csv](results/athena_baseline/q1_summary.csv).

| Danh mục (`category`) | Số đơn | Số lượng SP | Doanh thu (USD) | Đơn giá TB (USD) |
| --- | ---: | ---: | ---: | ---: |
| Electronics | 8.353 | 29.373 | 13.721.998,28 | 515,00 |
| Home | 8.348 | 29.258 | 4.548.017,36 | 173,74 |
| Sports | 8.396 | 29.629 | 3.667.755,51 | 138,07 |
| Fashion | 8.364 | 29.383 | 2.034.240,87 | 77,20 |
| Grocery | 8.274 | 29.238 | 921.014,35 | 34,99 |
| Books | 8.265 | 29.165 | 717.017,01 | 27,31 |

Nguồn: [q2_by_category.csv](results/athena_baseline/q2_by_category.csv).

![Doanh thu baseline theo danh mục](results/charts/01_revenue_by_category.png)

*Hình 1. Doanh thu baseline theo 6 danh mục sản phẩm (50.000 đơn hàng).*

![Thời gian chạy và dung lượng quét của 5 truy vấn baseline CSV](results/charts/04_athena_baseline_metrics.png)

*Hình 2. Thời gian xử lý engine và dung lượng quét của 5 truy vấn baseline CSV.*

Cả **5 truy vấn benchmark baseline** (`q1_summary`, `q2_by_category`, `q3_by_region`, `q4_by_payment_tier`, `q5_monthly_trend`) đều trả trạng thái **`SUCCEEDED`**. Toàn bộ 5 truy vấn đều quét đúng **`3.832.196 byte`** (100% dung lượng tệp CSV gốc) với thời gian xử lý engine từ **`504 ms` đến `737 ms`**. Kết quả này chứng minh đặc trưng của định dạng hướng dòng không nén (Athena phải đọc trọn toàn bộ tệp dù câu SQL chỉ dùng vài cột), làm cơ sở đối chiếu với Parquet/ORC ở Tuần 2–4. Chi tiết xem [query_metrics.csv](results/athena_baseline/query_metrics.csv).

## CSV và biểu đồ đầy đủ

| Tệp | Nội dung |
| --- | --- |
| [query_metrics.csv](results/athena_baseline/query_metrics.csv) | 5 mã `QueryExecutionId`, trạng thái, thời gian engine/total (ms) và `DataScannedInBytes` |
| [q1_summary.csv](results/athena_baseline/q1_summary.csv) | Tổng số đơn hàng (`50.000`), tổng sản phẩm và tổng doanh thu |
| [q2_by_category.csv](results/athena_baseline/q2_by_category.csv) | Thống kê 6 nhóm ngành hàng |
| [q3_by_region.csv](results/athena_baseline/q3_by_region.csv) | Thống kê 5 khu vực (`Ho Chi Minh`, `Ha Noi`, `Da Nang`, `Can Tho`, `Hai Phong`) |
| [q4_by_payment_tier.csv](results/athena_baseline/q4_by_payment_tier.csv) | Phân bổ 16 tổ hợp phương thức thanh toán × hạng khách hàng |
| [q5_monthly_trend.csv](results/athena_baseline/q5_monthly_trend.csv) | Xu hướng doanh thu và số đơn theo 12 tháng |
| [results/charts/](results/charts/) | 4 biểu đồ PNG đối chiếu trực tiếp từ bộ CSV Athena Tuần 1 |

## Kết luận và bước tiếp theo

Tuần 1 đã hoàn tất dựng hạ tầng AWS thật (S3, Glue Data Catalog, Athena Workgroup có giới hạn scan-size và Tags) cùng phép đo baseline cho định dạng CSV không nén.

**Tuần 2 (11/12 – 18/12)** sẽ nạp tập dữ liệu benchmark mở rộng (≤ 10 GB) lên S3 Raw Bucket, chạy AWS Glue Crawler tạo lược đồ gốc và triển khai AWS Glue ETL Jobs (worker `G.1X`, `Max Concurrency = 1`) chuyển đổi sang đủ **5 định dạng × 3 kiểu nén** (kèm kịch bản có/không partitioning).

## Các bản lưu bổ sung

[Báo cáo chi tiết trên GitHub](docs/FINAL_REPORT.md) · [PDF](docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.pdf) · [Word](docs/Bao_cao_tuan_1_Dien_toan_dam_may_24110275.docx) · [Excel số liệu và biểu đồ](docs/Bao_cao_tuan_1_Du_lieu_Athena_24110275.xlsx)

## Liên kết minh chứng để sao chép

- **Báo cáo đầy đủ và hồ sơ Tuần 1:** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/docs/FINAL_REPORT.md](https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/docs/FINAL_REPORT.md)
- **Snapshot xác thực hạ tầng AWS (Account `246409002077`, `us-east-1`, Tags):** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/evidence/aws_foundation_snapshot.json](https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/evidence/aws_foundation_snapshot.json)
- **Log xác thực thực thi 5 truy vấn Athena baseline:** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/evidence/athena_baseline_executions.json](https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/evidence/athena_baseline_executions.json)
- **6 tệp CSV kết quả và bảng đo hiệu năng Athena Tuần 1:** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/results/athena_baseline](https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/results/athena_baseline)
- **4 biểu đồ PNG Tuần 1:** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/results/charts](https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/results/charts)
- **Nhật ký và giờ công Tuần 1 (9,5 giờ):** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/docs/WORKLOG.md](https://github.com/thl1405/BenchmarkAWS_FinalTerm/blob/main/tuan_1/docs/WORKLOG.md)
- **6 ảnh chụp AWS Console & snapshot CLI (S3, Glue, Athena, Account `2464-0900-2077`):** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/evidence](https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/evidence)
- **Mã nguồn dựng hạ tầng & benchmark baseline:** [https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/scripts](https://github.com/thl1405/BenchmarkAWS_FinalTerm/tree/main/tuan_1/scripts)
