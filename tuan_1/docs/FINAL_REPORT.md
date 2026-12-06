# Báo cáo kỹ thuật Tuần 1 — Benchmarking Data Formats trên AWS

## 1. Phạm vi và mục tiêu Tuần 1
- **Đề tài:** Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression (Group: Data & Analytics).
- **Mục tiêu Tuần 1:** Nghiên cứu cơ chế lưu trữ/truy vấn của Amazon S3, AWS Glue và Amazon Athena; thiết kế kiến trúc hệ thống; thiết lập hạ tầng nền tảng trên AWS Learner Lab (`us-east-1`) kèm gắn tag và giới hạn dung lượng quét (scan-size limit).

## 2. Cơ sở kỹ thuật các định dạng & kiểu nén
1. **Định dạng hướng dòng (Row-based):**
   - `CSV`, `JSON`: Dễ đọc, phổ biến nhưng không lưu metadata cột, Athena phải quét toàn bộ file khi truy vấn `SELECT` cột cụ thể.
   - `Avro`: Lưu dạng nhị phân kèm schema, tối ưu cho serialization/streaming nhưng kém tối ưu hơn columnar cho truy vấn phân tích nhiều cột.
2. **Định dạng hướng cột (Columnar):**
   - `Parquet`, `ORC`: Hỗ trợ **column pruning** (chỉ đọc cột cần thiết) và **predicate pushdown** (lọc theo thống kê min/max từng block), giúp giảm mạnh `DataScannedInBytes` và thời gian chạy trên Athena.
3. **Nén (Compression) & Phân vùng (Partitioning):**
   - Nén giúp giảm dung lượng lưu trữ S3 và băng thông đọc, nhưng cần cân bằng chi phí CPU giải nén (ví dụ `SNAPPY` giải nén nhanh & splittable trong Parquet/ORC so với `GZIP` nén chặt hơn nhưng không splittable với text).
   - Partitioning (ví dụ theo `year`/`month` hoặc nhóm danh mục) giúp Athena bỏ qua các thư mục không liên quan.

## 3. Thiết kế hạ tầng nền tảng (AWS Learner Lab)
- **Region:** `us-east-1`
- **IAM Role:** Sử dụng `LabRole` có sẵn (không tạo mới IAM User/Role).
- **Tags chuẩn hóa:** `Project=BenchmarkDataFormats`, `Owner=24110275`.
- **Tài nguyên khởi tạo:**
  - `benchmark-raw-24110275`: Chứa dữ liệu nguồn (≤ 10 GB).
  - `benchmark-processed-24110275`: Chứa dữ liệu đầu ra theo cấu trúc `<format>/<compression>/<partition_mode>/`.
  - `benchmark-athena-results-24110275`: Chứa kết quả truy vấn của Athena.
  - `benchmark_formats_db` (Glue Database): Lưu metadata các bảng.
  - `benchmark-wg` (Athena Workgroup): Thiết lập `BytesScannedCutoffPerQuery = 1073741824` (1 GB) để đảm bảo không quét vượt ngưỡng gây tốn chi phí.

## 4. Rủi ro & lưu ý kiểm soát chi phí
- Kích hoạt **Block Public Access** trên toàn bộ S3 buckets.
- Giới hạn dataset ≤ 10 GB và bật scan-size limit trên Athena Workgroup.
- Kiểm tra AWS Billing / Cost Explorer sau mỗi phiên làm việc và dọn dẹp tài nguyên không dùng.
