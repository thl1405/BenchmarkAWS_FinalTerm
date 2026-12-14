# Báo cáo tiến độ Tuần 2 — Triển khai AWS Glue ETL & Kiểm chứng 18 biến thể định dạng

## TÓM TẮT

Báo cáo trình bày kết quả Tuần 2 của đề tài **Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression** (Nhóm: **Data & Analytics**). Trong Tuần 2, nhóm đã triển khai các thành phần xử lý cốt lõi trên **AWS Academy Learner Lab** (`Account ID: 246409002077`, `us-east-1`, `LabRole`): nạp tập dữ liệu **2.000.000 bản ghi** (`156.646.758 byte` CSV) lên S3 Raw, chạy **AWS Glue Crawler** (`benchmark-raw-v2-crawler`) và thực thi thành công **AWS Glue ETL Job** (`benchmark-convert-formats-job`, Glue 4.0, `G.1X`, 2 workers, `MaxConcurrentRuns = 1`) trong `212 giây` để tạo đủ **15 tổ hợp định dạng × kiểu nén** cùng **3 biến thể có phân vùng** theo `order_year` và `order_month`.

Toàn bộ **18 bảng** đã được đăng ký vào Glue Data Catalog (`benchmark_formats_db`) và kiểm chứng đọc thành công qua **Amazon Athena (`benchmark-wg`)** với `18/18` câu truy vấn `SELECT COUNT(*)` đạt `SUCCEEDED`, trả về chính xác `2.000.000` dòng. Sinh viên thực hiện là **Trần Hữu Lộc (`24110275`)**, tổng thời gian Tuần 2 là **10,0 giờ**.

---

## CHƯƠNG 1. MỞ RỘNG DỮ LIỆU VÀ CẤU HÌNH AWS GLUE

### 1.1 Tập dữ liệu benchmark 2.000.000 dòng
- Tệp nguồn `orders_2m.csv` được sinh từ cùng cấu trúc 12 cột như Tuần 1 (`seed = 24110275`), trải dài 730 ngày trong hai năm `2024–2025` (24 phân vùng `order_year`/`order_month`).
- Kích thước tệp CSV gốc là **`156.646.758 byte`** (`149,39 MiB`), tuân thủ giới hạn ≤ 10 GB và đảm bảo chi phí Glue/Athena ở mức tối thiểu trên ngân sách 50 USD.

### 1.2 Cấu hình Glue Crawler và Glue ETL Job
- **Glue Crawler (`benchmark-raw-v2-crawler`):** sử dụng `LabRole`, gắn 4 tags (`Project=BenchmarkDataFormats`, `Owner=24110275`, `Environment=LearnerLab`, `Week=Week2`), quét `s3://benchmark-raw-24110275/dataset_v2/csv/`.
- **Glue ETL Job (`benchmark-convert-formats-job`):** chạy mã PySpark tại [convert_formats_job.py](../glue/convert_formats_job.py) với `GlueVersion = 4.0`, `WorkerType = G.1X`, `NumberOfWorkers = 2`, `MaxConcurrentRuns = 1`, `LabRole`, bật CloudWatch metrics & continuous logging.
- **Chiến lược ghi dữ liệu:** DataFrame nguồn được `.repartition(4).cache()` trước khi ghi 15 biến thể không phân vùng (mỗi biến thể gồm 4 object cân bằng) và `.repartition(1, "order_year", "order_month")` cho 3 biến thể phân vùng (24 thư mục partition, mỗi partition 1 file gọn nhẹ).

---

## CHƯƠNG 2. KẾT QUẢ ĐO DUNG LƯỢNG S3 VÀ KIỂM CHỨNG ATHENA

### 2.1 So sánh dung lượng S3 của 15 tổ hợp định dạng × kiểu nén

| Định dạng | Không nén (`none`) | Nén nhanh (`snappy`/`gzip`) | Nén chặt (`gzip`/`bzip2`/`zlib`/`deflate`) |
| --- | ---: | ---: | ---: |
| **CSV** | 147,48 MiB | 37,48 MiB (`gzip`) | 22,18 MiB (`bzip2`) |
| **JSON** | 473,64 MiB | 47,47 MiB (`gzip`) | 23,56 MiB (`bzip2`) |
| **Parquet** | 44,04 MiB | 31,36 MiB (`snappy`) | 24,22 MiB (`gzip`) |
| **ORC** | 65,39 MiB | 38,99 MiB (`snappy`) | 28,64 MiB (`zlib`) |
| **Avro** | 165,33 MiB | 65,74 MiB (`snappy`) | 43,33 MiB (`deflate`) |

**Nhận xét chính:**
- **JSON không nén** chiếm tới **473,64 MiB** (tăng `217,05%` so với CSV gốc) do phải lặp lại tên 12 khóa JSON ở mỗi bản ghi.
- **Parquet** và **ORC** ngay cả khi không nén đã nhỏ hơn CSV gốc `56–70%` nhờ lưu trữ hướng cột và kỹ thuật mã hóa từ điển/RLE; khi kết hợp `snappy` hoặc `gzip`/`zlib` giảm tới **79–84%** dung lượng.
- **BZIP2** trên CSV/JSON nén nhỏ nhất (`22,18 MiB` và `23,56 MiB`), nhưng đánh đổi thời gian xử lý giải nén rất cao khi Athena đọc (`5.524 ms` và `5.097 ms`, gấp ~5 lần `gzip`).

### 2.2 Kiểm chứng đọc trên Amazon Athena (`SELECT COUNT(*)`)
- Toàn bộ **18/18 bảng** (`orders_w2_*`) đều đạt **`SUCCEEDED`** và trả về **`2.000.000` bản ghi** khớp tuyệt đối với nguồn.
- Toàn bộ 4 bảng **Parquet** chỉ quét **`0 byte`** cho câu lệnh `SELECT COUNT(*)` vì Athena đọc trực tiếp tổng số dòng từ metadata footer của tệp Parquet.
- Hai bảng **ORC** (`orc_none`, `orc_snappy`) chỉ quét `67.072` và `66.745 byte` metadata.

---

## CHƯƠNG 3. KẾT LUẬN VÀ KẾ HOẠCH TUẦN 3

Tuần 2 đã hoàn thiện toàn bộ hạ tầng chuyển đổi dữ liệu đa định dạng và xác thực tính đúng đắn của dữ liệu trên Athena.

**Kế hoạch Tuần 3 (18/12/2026 – 25/12/2026):**
1. Thiết lập giám sát **CloudWatch** (thu thập log/metrics của Glue ETL Job và Athena Workgroup).
2. Rà soát bảo mật, quyền `LabRole`, trạng thái mã hóa & tag toàn bộ tài nguyên.
3. Đóng gói hạ tầng nền tảng thành **CloudFormation IaC template** và chạy thử nghiệm trước bộ truy vấn benchmark tổng hợp cho Tuần 4.
