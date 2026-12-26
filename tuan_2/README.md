# Tuần 2: Chuyển đổi 5 định dạng × 3 kiểu nén bằng AWS Glue và Kiểm thử Athena — Đo lường hiệu năng định dạng dữ liệu trên AWS (Data & Analytics)

Trần Hữu Lộc (`24110275`), học phần Cloud Computing – Đợt 2, HK1 2026–2027. GVHD: ThS. Huỳnh Xuân Phụng.

[Tổng quan dự án](../README.md) · [Hồ sơ Tuần 1](../tuan_1/README.md) · [Báo cáo kỹ thuật Tuần 2](docs/FINAL_REPORT.md) · [Nhật ký công việc](docs/WORKLOG.md)

## Mục tiêu và phần đã thực hiện

Tuần 2 triển khai các thành phần lõi trên **AWS Learner Lab** (`Account ID: 246409002077`, vùng `us-east-1`, IAM `LabRole`) và kiểm thử từng thành phần:
1. Mở rộng tập dữ liệu chuẩn lên **2.000.000 đơn hàng** (`156.646.758 byte` ≈ 149,39 MiB CSV, 12 cột, trải dài 24 tháng năm 2024–2025) và nạp lên `s3://benchmark-raw-24110275/dataset_v2/csv/orders_2m.csv`.
2. Tạo và chạy **AWS Glue Crawler** (`benchmark-raw-v2-crawler`) quét tập dữ liệu thô vào `benchmark_formats_db`.
3. Viết và chạy **AWS Glue ETL Job** (`benchmark-convert-formats-job`, Glue 4.0, `G.1X`, 2 workers, `MaxConcurrentRuns = 1`, `LabRole`) chuyển đổi dữ liệu sang đủ **15 tổ hợp không phân vùng** (5 định dạng × 3 kiểu nén) và **3 biến thể có phân vùng** theo `order_year`, `order_month` (`SUCCEEDED` trong `212 giây`).
4. Đăng ký toàn bộ **18 bảng** vào `benchmark_formats_db` và chạy `SELECT COUNT(*)` trên **Amazon Athena (`benchmark-wg`)**: **18/18 bảng đạt `SUCCEEDED`** và trả về chính xác **`2.000.000` bản ghi**.

## Phân công và thời gian

| Sinh viên | Phần chính | Phần chung | Giờ Tuần 2 |
| --- | --- | --- | ---: |
| Trần Hữu Lộc (`24110275`) | Sinh và nạp tập dữ liệu 2 triệu dòng, cấu hình Glue Crawler & Glue ETL PySpark, kiểm thử 18 bảng Athena, đo dung lượng S3 & viết báo cáo | Đối chiếu ràng buộc Learner Lab (`G.1X`, `Max Concurrency = 1`) và tổng hợp hồ sơ Tuần 2 | 10,0 |

Tổng **10,0 giờ** đã được sinh viên xác nhận theo tuần (đạt mức tối thiểu ≥ 8 giờ/tuần). [Nhật ký và đầu việc](docs/WORKLOG.md) · [CSV](worklog.csv).

## Đầu vào và đối chiếu với Tuần 1

Cả hai tuần dùng chung lược đồ giao dịch 12 cột (`order_id`, `order_date`, `order_year`, `order_month`, `region`, `category`, `payment_method`, `quantity`, `unit_price`, `discount_rate`, `total_amount`, `customer_tier`), nhưng mở rộng quy mô dữ liệu và phạm vi định dạng:

| Tiêu chí | Tuần 1 (Baseline CSV) | Tuần 2 (Đa định dạng & Nén) |
| --- | --- | --- |
| Quy mô tập dữ liệu | `50.000` bản ghi (`3.832.196 byte` ≈ 3,65 MiB) | `2.000.000` bản ghi (`156.646.758 byte` ≈ 149,39 MiB, gấp **40 lần**) |
| Khoảng thời gian dữ liệu | 12 tháng năm 2025 | 24 tháng năm 2024–2025 (24 phân vùng `order_year`/`order_month`) |
| Số biến thể & bảng Athena | 1 bảng CSV không nén (`raw_orders_baseline`) | 18 bảng (`15` tổ hợp 5 định dạng × 3 nén + `3` biến thể phân vùng) |
| Hành vi quét `COUNT(*)` trên Athena | Quét 100% file CSV (`3.832.196 byte`) | CSV/JSON/Avro quét toàn bộ file; **Parquet quét `0 byte`** nhờ metadata footer |

## Kết quả đo dung lượng S3 và kiểm thử 18 biến thể

Tập dữ liệu gốc CSV không nén có kích thước **156.646.758 byte** (`149,39 MiB`). Sau khi chuyển đổi bằng AWS Glue ETL (`convert_formats_job.py`), dung lượng lưu trữ S3 của 15 tổ hợp không phân vùng và 3 biến thể phân vùng được thống kê tại [s3_storage_benchmark.csv](results/s3_storage_benchmark.csv) và kiểm chứng đọc trên Athena tại [athena_week2_validation.csv](results/athena_week2_validation.csv).

| Biến thể (`variant`) | Định dạng | Nén | Phân vùng | Dung lượng S3 (MiB) | Tiết kiệm vs Raw CSV | Thời gian Glue ghi (s) | Athena `COUNT(*)` Scanned (byte) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| `csv_none` | CSV | `none` | Không | 147,48 | 1,28% | 4,85 | 154.649.648 |
| `csv_gzip` | CSV | `gzip` | Không | 37,48 | 74,91% | 5,84 | 39.295.901 |
| `csv_bzip2` | CSV | `bzip2` | Không | 22,18 | 85,15% | 8,59 | 23.255.664 |
| `json_none` | JSON | `none` | Không | 473,64 | -217,05% | 4,55 | 496.656.625 |
| `json_gzip` | JSON | `gzip` | Không | 47,47 | 68,22% | 5,87 | 49.779.341 |
| `json_bzip2` | JSON | `bzip2` | Không | 23,56 | 84,23% | 35,51 | 24.708.985 |
| `parquet_none` | Parquet | `none` | Không | 44,04 | 70,52% | 5,20 | 0 |
| `parquet_snappy` | Parquet | `snappy` | Không | 31,36 | 79,01% | 2,87 | 0 |
| `parquet_gzip` | Parquet | `gzip` | Không | 24,22 | 83,79% | 3,72 | 0 |
| `orc_none` | ORC | `none` | Không | 65,39 | 56,23% | 4,45 | 67.072 |
| `orc_snappy` | ORC | `snappy` | Không | 38,99 | 73,90% | 3,56 | 66.745 |
| `orc_zlib` | ORC | `zlib` | Không | 28,64 | 80,83% | 3,73 | 30.028.820 |
| `avro_none` | Avro | `none` | Không | 165,33 | -10,67% | 4,73 | 173.664.631 |
| `avro_snappy` | Avro | `snappy` | Không | 65,74 | 56,00% | 3,41 | 68.979.858 |
| `avro_deflate` | Avro | `deflate` | Không | 43,33 | 70,99% | 5,79 | 45.486.463 |
| `part_parquet_snappy` | Parquet | `snappy` | Có (24 tháng) | 31,13 | 79,16% | 12,94 | 0 |
| `part_orc_snappy` | ORC | `snappy` | Có (24 tháng) | 34,32 | 77,02% | 10,69 | 35.991.086 |
| `part_csv_gzip` | CSV | `gzip` | Có (24 tháng) | 32,71 | 78,11% | 17,10 | 34.293.795 |

![Dung lượng lưu trữ S3 theo định dạng và kiểu nén](results/charts/01_s3_storage_size_by_format.png)

*Hình 1. Dung lượng lưu trữ trên S3 của 15 biến thể không phân vùng (2.000.000 bản ghi).*

![Mức tiết kiệm dung lượng so với CSV gốc](results/charts/02_space_saving_vs_raw_csv.png)

*Hình 2. Mức tiết kiệm dung lượng S3 (%) của từng biến thể so với tệp CSV gốc không nén.*

![Dung lượng quét Athena khi kiểm tra COUNT(*)](results/charts/03_athena_count_scan_bytes.png)

*Hình 3. Dung lượng dữ liệu quét trên Amazon Athena khi chạy `SELECT COUNT(*)` cho 18 bảng.*

## Kết luận và bước tiếp theo

Tuần 2 đã triển khai và kiểm chứng thành công trọn vẹn pipeline chuyển đổi 5 định dạng × 3 kiểu nén và phân vùng bằng AWS Glue trên tập dữ liệu 2.000.000 bản ghi. Kết quả ban đầu cho thấy JSON không nén làm phình dung lượng gấp 3,17 lần CSV (`473,64 MiB`), trong khi Parquet (`snappy`/`gzip`) giảm 79–84% dung lượng và đạt `0 byte` quét cho truy vấn đếm metadata.

**Tuần 3 (18/12 – 25/12)** sẽ tích hợp giám sát **Amazon CloudWatch** (metrics của Glue Job và Athena Workgroup), rà soát bảo mật/IAM/Tags và tự động hóa hạ tầng dưới dạng **IaC (CloudFormation)**.

## Các bản lưu bổ sung

[Báo cáo chi tiết trên GitHub](docs/FINAL_REPORT.md) · [PDF](docs/Bao_cao_Tuan_2_24110275.pdf) · [Word](docs/Bao_cao_Tuan_2_24110275.docx) · [Excel số liệu và biểu đồ](docs/Du_lieu_phan_tich_Tuan_2_24110275.xlsx)

## Liên kết minh chứng để sao chép

- **Báo cáo kỹ thuật Tuần 2:** [tuan_2/docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)
- **Mã nguồn Glue PySpark ETL:** [tuan_2/glue/convert_formats_job.py](glue/convert_formats_job.py)
- **DDL mẫu các bảng Athena Tuần 2:** [tuan_2/athena/create_week2_tables.sql](athena/create_week2_tables.sql)
- **Scripts tạo dữ liệu, chạy Glue và kiểm chứng Athena:** [tuan_2/scripts/](scripts/)
- **Bảng CSV dung lượng S3 và kết quả kiểm chứng Athena:** [tuan_2/results/](results/)
- **3 ảnh chụp AWS Console & snapshot Glue/S3 (`Account 2464-0900-2077`):** [tuan_2/evidence/](evidence/)
- **Nhật ký công việc Tuần 2 (10,0 giờ):** [tuan_2/docs/WORKLOG.md](docs/WORKLOG.md) · [tuan_2/worklog.csv](worklog.csv)
