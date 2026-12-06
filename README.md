# Đo lường hiệu năng định dạng dữ liệu (CSV, JSON, Parquet, ORC, Avro) và nén trên AWS

Đồ án thực hành học phần **Điện toán đám mây**: xây dựng luồng chuẩn hóa và chuyển đổi một tập dữ liệu chung (≤ 10 GB) sang 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) kết hợp tối thiểu 3 kiểu nén và các phương án phân vùng (partitioning), lưu trữ trên Amazon S3, quản lý lược đồ bằng AWS Glue và đo lường thời gian thực thi, dung lượng quét cùng chi phí truy vấn trên Amazon Athena.

Đề tài thuộc nhóm **Data & Analytics** (`Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression`), triển khai thực tế trên **AWS Academy Learner Lab** tại vùng `us-east-1` (`Account ID: 246409002077`) sử dụng `LabRole`. Hồ sơ được tổ chức theo 4 tuần từ thiết kế kiến trúc, dựng hạ tầng nền tảng, đo baseline CSV, chuyển đổi dữ liệu bằng Glue ETL, đến chạy bộ ≥ 8 truy vấn benchmark và tổng hợp khuyến nghị.

**Cập nhật ngày 06/12/2026 (Tuần 1): đã khởi tạo thực tế hạ tầng nền tảng trên AWS (`us-east-1`), nạp tập dữ liệu baseline 50.000 bản ghi (`3.832.196 byte`), tạo bảng Glue `raw_orders_baseline` và thực thi thành công 5 truy vấn Athena đầu tiên qua Workgroup `benchmark-wg`.** [Hồ sơ Tuần 1](tuan_1/README.md) · [Báo cáo kỹ thuật Tuần 1](tuan_1/docs/FINAL_REPORT.md).

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Điện toán đám mây (Cloud Computing) – Đợt 2, năm học 2026–2027 |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Trần Hữu Lộc (`24110275` – Trưởng nhóm) |
| Nhóm đề tài | Data & Analytics |
| Phạm vi dữ liệu | Tập dữ liệu chuẩn ≤ 10 GB; ≥ 5 định dạng × 3 kiểu nén; ≥ 8 truy vấn benchmark |
| Dịch vụ AWS | Amazon S3, AWS Glue (Crawler, Data Catalog, ETL), Amazon Athena (Workgroup) |
| Môi trường thực hành | AWS Academy Learner Lab tại vùng `us-east-1` (`Account 246409002077`), dùng IAM `LabRole` có sẵn |

## Kết quả nổi bật và lộ trình 4 tuần

| Nội dung | Kết quả và phạm vi đã kiểm chứng | Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1:** Hạ tầng nền tảng & Baseline CSV | Tạo 3 S3 buckets (BPA, AES256, gắn 4 Tags), Glue DB `benchmark_formats_db`, Athena Workgroup `benchmark-wg` (`BytesScannedCutoffPerQuery = 1.073.741.824 byte`); chạy **5/5 truy vấn Athena `SUCCEEDED`** trên `50.000` bản ghi (`3.832.196 byte`/query) | [Hồ sơ Tuần 1](tuan_1/README.md) · [Metrics CSV](tuan_1/results/athena_baseline/query_metrics.csv) · [Snapshot AWS](tuan_1/evidence/aws_foundation_snapshot.json) |
| **Tuần 2:** Glue ETL & chuyển đổi dữ liệu | *Dự kiến 11/12 – 18/12:* Nạp tập dữ liệu chính lên S3 Raw, chạy Glue Crawler và Glue ETL Jobs chuyển đổi sang 5 định dạng × 3 kiểu nén (có/không partition) | *Đang cập nhật* |
| **Tuần 3:** Tích hợp, giám sát & IaC | *Dự kiến 18/12 – 25/12:* Tích hợp quy trình, thiết lập giám sát CloudWatch, rà soát bảo mật/quyền và tự động hóa triển khai (IaC) | *Đang cập nhật* |
| **Tuần 4:** Benchmark tổng thể & báo cáo | *Dự kiến 25/12 – 01/01:* Thực thi ≥ 8 truy vấn trên Athena đo Execution Time & Data Scanned, tối ưu chi phí, dọn dẹp tài nguyên, hoàn thiện báo cáo & video demo | *Đang cập nhật* |

## Kiến trúc hệ thống

![Sơ đồ kiến trúc hệ thống Benchmarking Data Formats trên AWS](docs/architecture.png)

*Hình 1. Sơ đồ thiết kế luồng lưu trữ, chuyển đổi, quản lý lược đồ và đo lường hiệu năng truy vấn trên AWS. [Giải thích kiến trúc](docs/architecture.md).*

| Bước | Thành phần | Trách nhiệm và đầu ra |
| --- | --- | --- |
| 1 | Tập dữ liệu gốc (≤ 10 GB) | Dữ liệu đơn hàng thương mại điện tử (12 cột, gồm khóa phân vùng `order_year`, `order_month`) dùng chung cho mọi phép thử. |
| 2 | Amazon S3 (Raw Bucket) | Lưu trữ dữ liệu thô tại `benchmark-raw-24110275`, bật Block Public Access, mã hóa `AES256` và gắn tag `Project`, `Owner`, `Environment`, `Week`. |
| 3 | AWS Glue ETL Jobs | Đọc dữ liệu từ S3 Raw bằng PySpark (`G.1X`, `LabRole`, `Max Concurrency = 1`) và chuyển đổi sang `CSV`, `JSON`, `Parquet`, `ORC`, `Avro` kết hợp các kiểu nén và tùy chọn partitioning. |
| 4 | Amazon S3 (Processed Bucket) | Lưu dữ liệu đã chuyển đổi tại `benchmark-processed-24110275` theo cấu trúc `<format>/<compression>/<partition_mode>/`. |
| 5 | AWS Glue Data Catalog | Quản lý metadata các bảng gốc (`raw_orders_baseline`) và bảng benchmark trong database `benchmark_formats_db`. |
| 6 | Amazon Athena (Workgroup) | Thực thi truy vấn SQL qua Workgroup `benchmark-wg` (bật `EnforceWorkGroupConfiguration` và giới hạn `BytesScannedCutoffPerQuery = 1 GiB`). |
| 7 | Amazon S3 (Results Bucket) | Lưu toàn bộ kết quả truy vấn CSV và metadata thực thi tại `benchmark-athena-results-24110275/queries/`. |
| 8 | Giám sát & Phân tích | Thu thập `EngineExecutionTimeInMillis`, `DataScannedInBytes`, dung lượng S3, CloudWatch Metrics và tổng hợp biểu đồ khuyến nghị. |

### Một số quyết định thiết kế

- **Cố định tập dữ liệu đầu vào:** toàn bộ 5 định dạng và 3 kiểu nén đều được sinh ra từ cùng một tập dữ liệu gốc có cấu trúc 12 cột hỗn hợp (`BIGINT`, `INT`, `DOUBLE`, `STRING`) để phép so sánh công bằng.
- **Đo baseline CSV ngay từ Tuần 1:** kết quả Tuần 1 cho thấy cả 5 truy vấn trên định dạng CSV không nén đều phải quét đủ `3.832.196 byte` (100% dung lượng file) dù chỉ chọn 1–4 cột, làm mốc đối chứng định lượng cho định dạng hướng cột (`Parquet`, `ORC`) ở Tuần 2–4.
- **Tách riêng 3 S3 Buckets:** tách biệt dữ liệu gốc (`raw`), dữ liệu thử nghiệm (`processed`) và kết quả truy vấn (`athena-results`) giúp kiểm soát dung lượng và dọn dẹp tài nguyên dễ dàng cuối kỳ.
- **Áp đặt giới hạn quét trên Athena Workgroup:** bật `EnforceWorkGroupConfiguration` với `BytesScannedCutoffPerQuery = 1.073.741.824` byte (1 GiB) để tránh truy vấn quét nhầm gây tốn budget trên AWS Learner Lab.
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

## Tài liệu chi tiết

- [Kiến trúc hệ thống](docs/architecture.md) · [Sơ đồ kiến trúc PNG](docs/architecture.png)
- [Hồ sơ và kết quả Tuần 1](tuan_1/README.md)
- [Báo cáo kỹ thuật Tuần 1](tuan_1/docs/FINAL_REPORT.md)
- [Nhật ký công việc Tuần 1](tuan_1/docs/WORKLOG.md) · [CSV](tuan_1/worklog.csv)
- [Script dựng hạ tầng và chạy baseline Tuần 1](tuan_1/scripts/)
- [DDL và truy vấn SQL baseline Tuần 1](tuan_1/athena/)
- [Kết quả CSV và biểu đồ Tuần 1](tuan_1/results/)
- [Minh chứng xác thực AWS Tuần 1](tuan_1/evidence/)
