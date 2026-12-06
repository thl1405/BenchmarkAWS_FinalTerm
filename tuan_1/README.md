# Tuần 1: Nền tảng, Kiến trúc và Ma trận Benchmark — Đo lường hiệu năng định dạng dữ liệu trên AWS (Data & Analytics)

Trần Hữu Lộc (`24110275`), học phần Cloud Computing – Đợt 2, HK1 2026–2027. GVHD ThS. Huỳnh Xuân Phụng.

[Tổng quan dự án](../README.md) · [Kiến trúc hệ thống](../docs/architecture.md) · [Báo cáo kỹ thuật Tuần 1](docs/FINAL_REPORT.md) · [Nhật ký công việc](docs/WORKLOG.md)

## Mục tiêu và phần đã thực hiện

Tuần 1 xác định kiến trúc hệ thống benchmark 5 định dạng (`CSV`, `JSON`, `Parquet`, `ORC`, `Avro`) × 3 kiểu nén, các tiêu chí đo lường (`Execution Time`, `Data Scanned`, dung lượng lưu trữ S3) và khởi tạo hạ tầng nền tảng trên **AWS Learner Lab** (`us-east-1`). Kiến trúc sử dụng **Amazon S3**, **AWS Glue** (`Data Catalog`, `Crawler`, `ETL`) và **Amazon Athena** (`Workgroup` có giới hạn scan-size), gắn đầy đủ tag `Project` và `Owner` với `LabRole`.

Bộ script nền tảng trong [scripts/](scripts/) gồm [cấu hình dùng chung](scripts/00_config.ps1), [khởi tạo S3](scripts/01_setup_s3.ps1), [khởi tạo Glue & Athena](scripts/02_setup_glue_athena.ps1) và [kiểm tra tài nguyên](scripts/03_verify_foundation.ps1). [Giải thích kiến trúc và dịch vụ](../docs/architecture.md).

## Phân công và thời gian

| Sinh viên | Phần chính | Phần chung | Giờ Tuần 1 |
| --- | --- | --- | ---: |
| Trần Hữu Lộc (`24110275`) | Nghiên cứu S3/Glue/Athena, thiết kế kiến trúc, viết script dựng hạ tầng, gắn tag & lập báo cáo | Kiến trúc, đối chiếu ràng buộc Learner Lab và hồ sơ Tuần 1 | 8,5 |

Tổng **8,5 giờ** đã được sinh viên xác nhận theo tuần (đạt mức tối thiểu ≥ 8 giờ/tuần). [Nhật ký và đầu việc](docs/WORKLOG.md) · [CSV](worklog.csv).

## Ma trận thiết kế thử nghiệm (5 Formats × 3 Compressions)

| Định dạng | Nhóm lưu trữ | Kiểu nén dự kiến | Mục tiêu kiểm chứng |
| --- | --- | --- | --- |
| **CSV** | Row-based (Text) | `NONE`, `GZIP`, `BZIP2` | Baseline dễ đọc, dung lượng lớn, quét toàn bộ cột |
| **JSON** | Row-based (Semi-structured) | `NONE`, `GZIP`, `SNAPPY` | Chi phí parse cao, kiểm tra mức giảm dung lượng khi nén |
| **Parquet** | Columnar | `NONE`, `GZIP`, `SNAPPY` | Column pruning & predicate pushdown tối ưu cho Athena |
| **ORC** | Columnar | `NONE`, `ZLIB`, `SNAPPY` | So sánh tỷ lệ nén và tốc độ quét với Parquet |
| **Avro** | Row-based (Binary) | `NONE`, `DEFLATE`, `SNAPPY` | Định dạng nhị phân hỗ trợ schema evolution |

## Hạ tầng nền tảng đã thiết kế (Tuần 1)

| Thành phần | Tên tài nguyên | Cấu hình chính |
| --- | --- | --- |
| **S3 Raw Bucket** | `benchmark-raw-24110275` | Lưu dataset gốc (≤ 10 GB), Block Public Access, Tag `Project`, `Owner` |
| **S3 Processed Bucket** | `benchmark-processed-24110275` | Lưu output 5 định dạng × 3 kiểu nén (partitioned & non-partitioned) |
| **S3 Results Bucket** | `benchmark-athena-results-24110275` | Lưu kết quả truy vấn Athena |
| **Glue Database** | `benchmark_formats_db` | Quản lý metadata các bảng benchmark |
| **Athena Workgroup** | `benchmark-wg` | Bật `BytesScannedCutoffPerQuery` (giới hạn 1 GB/query) kiểm soát chi phí |

## Kết luận và bước tiếp theo

Tuần 1 đã hoàn tất thiết kế kiến trúc, ma trận benchmark và bộ script dựng hạ tầng nền tảng tuân thủ ràng buộc AWS Learner Lab.

**Tuần 2 (11/12 – 18/12)** sẽ nạp tập dữ liệu mẫu (≤ 10 GB) lên S3 Raw Bucket, chạy Glue Crawler tạo lược đồ gốc và triển khai AWS Glue ETL Jobs chuyển đổi sang đủ 5 định dạng × 3 kiểu nén (có/không partitioning).

## Liên kết minh chứng để sao chép

- **Báo cáo kỹ thuật Tuần 1:** [tuan_1/docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)
- **Nhật ký và phân công Tuần 1 (8,5 giờ):** [tuan_1/docs/WORKLOG.md](docs/WORKLOG.md) · [tuan_1/worklog.csv](worklog.csv)
- **Kiến trúc hệ thống:** [docs/architecture.md](../docs/architecture.md)
- **Mã nguồn nền tảng S3, Glue và Athena:** [tuan_1/scripts/](scripts/)
- **Hướng dẫn ảnh chụp minh chứng (Account ID, Region, Time, Tags):** [tuan_1/evidence/README.md](evidence/README.md)
