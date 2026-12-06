# Đo lường hiệu năng định dạng dữ liệu (CSV, JSON, Parquet, ORC, Avro) và nén trên AWS

Đồ án thực hành học phần **Điện toán đám mây**: xây dựng hệ thống chuyển đổi một tập dữ liệu chung (≤ 10 GB) sang 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) với tối thiểu 3 kiểu nén và các phương án phân vùng (partitioning), lưu trữ trên Amazon S3, quản lý lược đồ bằng AWS Glue và đo lường thời gian thực thi, dung lượng quét cùng chi phí truy vấn bằng Amazon Athena.

Đề tài thuộc nhóm **Data & Analytics** (`Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression`), triển khai thực tế trên **AWS Learner Lab** tại vùng `us-east-1` sử dụng `LabRole`. Hồ sơ được tổ chức theo 4 tuần từ thiết kế kiến trúc, dựng hạ tầng nền tảng, chuyển đổi dữ liệu bằng Glue ETL, đến chạy bộ ≥ 8 truy vấn benchmark và tổng hợp khuyến nghị.

**Cập nhật Tuần 1 (04/12/2026 – 11/12/2026): hoàn tất thiết kế kiến trúc, ma trận thử nghiệm 5 định dạng × 3 kiểu nén và bộ script dựng hạ tầng nền tảng S3, Glue Data Catalog, Athena Workgroup.** [Báo cáo kỹ thuật Tuần 1](tuan_1/docs/FINAL_REPORT.md) · [Hồ sơ Tuần 1](tuan_1/README.md).

| Thông tin | Chi tiết |
| --- | --- |
| Học phần | Điện toán đám mây (Cloud Computing) – Đợt 2, năm học 2026–2027 |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Trần Hữu Lộc (`24110275` – Trưởng nhóm) |
| Nhóm đề tài | Data & Analytics |
| Phạm vi dữ liệu | Tập dữ liệu chuẩn ≤ 10 GB; 5 định dạng × 3 kiểu nén; ≥ 8 truy vấn benchmark |
| Dịch vụ AWS | Amazon S3, AWS Glue (Crawler, Data Catalog, ETL), Amazon Athena (Workgroup) |
| Môi trường thực hành | AWS Learner Lab tại vùng `us-east-1`, dùng IAM `LabRole` có sẵn |

## Kết quả nổi bật và lộ trình 4 tuần

| Nội dung | Trạng thái và phạm vi thực hiện | Hồ sơ đối chiếu |
| --- | --- | --- |
| **Tuần 1:** Kiến trúc & nền tảng | Hoàn tất thiết kế kiến trúc, ma trận 5×3 định dạng/nén, script dựng 3 S3 buckets (gắn tag), Glue DB và Athena Workgroup có giới hạn scan-size 1 GB | [Hồ sơ Tuần 1](tuan_1/README.md) · [Script nền tảng](tuan_1/scripts/) |
| **Tuần 2:** Glue ETL & chuyển đổi dữ liệu | *Dự kiến 11/12 – 18/12:* Nạp dataset gốc lên S3 Raw, chạy Glue Crawler và Glue ETL Jobs chuyển đổi sang 5 định dạng × 3 kiểu nén (có/không partition) | *Đang cập nhật* |
| **Tuần 3:** Tích hợp, giám sát & IaC | *Dự kiến 18/12 – 25/12:* Tích hợp quy trình, thiết lập giám sát CloudWatch, rà soát bảo mật/quyền và tự động hóa triển khai (IaC) | *Đang cập nhật* |
| **Tuần 4:** Benchmark tổng thể & báo cáo | *Dự kiến 25/12 – 01/01:* Thực thi ≥ 8 truy vấn trên Athena đo Execution Time & Data Scanned, tối ưu chi phí, dọn dẹp tài nguyên, hoàn thiện báo cáo & video demo | *Đang cập nhật* |

## Kiến trúc hệ thống

Chi tiết sơ đồ và luồng dữ liệu xem tại [Giải thích kiến trúc](docs/architecture.md).

| Bước | Thành phần | Trách nhiệm và đầu ra |
| --- | --- | --- |
| 1 | Tập dữ liệu gốc (≤ 10 GB) | Dữ liệu đầu vào chung (CSV/JSON) được chuẩn hóa lược đồ trước khi nhân bản sang các định dạng thử nghiệm. |
| 2 | Amazon S3 (Raw Bucket) | Lưu trữ bản ghi thô tại `benchmark-raw-24110275`, bật Block Public Access và gắn tag `Project`, `Owner`. |
| 3 | AWS Glue Crawler & Catalog | Quét dữ liệu gốc và các phân vùng đầu ra để đăng ký metadata/bảng vào database `benchmark_formats_db`. |
| 4 | AWS Glue ETL Jobs | Đọc dữ liệu từ S3 Raw và chuyển đổi sang `CSV`, `JSON`, `Parquet`, `ORC`, `Avro` kết hợp các kiểu nén và tùy chọn partitioning. |
| 5 | Amazon S3 (Processed Bucket) | Lưu dữ liệu đã chuyển đổi tại `benchmark-processed-24110275` theo cấu trúc `<format>/<compression>/<partition_mode>/`. |
| 6 | Amazon Athena (Workgroup) | Thực thi bộ ≥ 8 truy vấn SQL qua Workgroup `benchmark-wg` (giới hạn `BytesScannedCutoffPerQuery = 1 GB`), ghi kết quả vào `benchmark-athena-results-24110275`. |
| 7 | Tổng hợp & CloudWatch | Thu thập `EngineExecutionTimeInMillis`, `DataScannedInBytes`, dung lượng S3 và chi phí ước tính để đối chiếu, vẽ biểu đồ khuyến nghị. |

### Một số quyết định thiết kế

- **Cố định tập dữ liệu đầu vào:** toàn bộ 5 định dạng và 3 kiểu nén đều được sinh ra từ cùng một tập dữ liệu gốc (≤ 10 GB) để đảm bảo phép so sánh công bằng.
- **Tách riêng 3 S3 Buckets:** tách biệt dữ liệu gốc (`raw`), dữ liệu thử nghiệm (`processed`) và kết quả truy vấn (`athena-results`) giúp kiểm soát dung lượng và dọn dẹp tài nguyên dễ dàng cuối kỳ.
- **Áp đặt giới hạn quét trên Athena Workgroup:** bật `EnforceWorkGroupConfiguration` với `BytesScannedCutoffPerQuery = 1 GB` để tránh truy vấn lỗi gây tiêu tốn budget trên AWS Learner Lab.
- **Tuân thủ ràng buộc AWS Learner Lab:** mọi dịch vụ triển khai tại `us-east-1`, sử dụng `LabRole` có sẵn, gắn đầy đủ tag `Project=BenchmarkDataFormats` và `Owner=24110275`, chạy Glue Job tuần tự (`Max Concurrency = 1`).

### Các cấu hình chính và lý do lựa chọn

| Cấu hình trong dự án | Giá trị hoặc cách tổ chức | Mục đích |
| --- | --- | --- |
| Region | `us-east-1` | Vùng mặc định được hỗ trợ đầy đủ trên AWS Learner Lab |
| IAM Role | `LabRole` (có sẵn) | Tuân thủ quy định không tự tạo IAM User/Role mới trong Learner Lab |
| Tags chuẩn hóa | `Project=BenchmarkDataFormats`, `Owner=24110275` | Truy vết tài nguyên, thống kê chi phí và dọn dẹp cuối phiên |
| Athena Workgroup | `benchmark-wg`, `BytesScannedCutoffPerQuery = 1073741824` (1 GB) | Kiểm soát chi phí truy vấn Athena, ngăn quét dữ liệu ngoài dự kiến |
| S3 Public Access | `BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets = true` | Bảo mật dữ liệu lưu trữ theo chuẩn best practice |
| Lưu trữ đầu ra | `s3://benchmark-processed-24110275/<format>/<compression>/` | Tách biệt rõ từng tổ hợp định dạng và kiểu nén để Glue Crawler nhận diện chính xác |

## Tài liệu chi tiết

- [Kiến trúc hệ thống](docs/architecture.md)
- [Hồ sơ và kết quả Tuần 1](tuan_1/README.md)
- [Báo cáo kỹ thuật Tuần 1](tuan_1/docs/FINAL_REPORT.md)
- [Nhật ký công việc Tuần 1](tuan_1/docs/WORKLOG.md) · [CSV](tuan_1/worklog.csv)
- [Scripts dựng hạ tầng nền tảng Tuần 1](tuan_1/scripts/)
- [Hướng dẫn lưu minh chứng Tuần 1](tuan_1/evidence/README.md)
