# Báo cáo Tổng kết Đồ án — Benchmarking Data Formats, Compression, Partitioning & File Size trên AWS (Phase 1)

| Thông tin | Chi tiết |
| --- | --- |
| Đề tài | Benchmarking Data Formats: CSV, JSON, Parquet, ORC, Avro, and Compression (Group: Data & Analytics) |
| Học phần | Điện toán đám mây (Cloud Computing) – Đợt 2, HK1 2026–2027 |
| Lớp học phần | `261CLCO332779_04` |
| Giảng viên hướng dẫn | ThS. Huỳnh Xuân Phụng |
| Sinh viên thực hiện | Trần Hữu Lộc (`24110275` – Trưởng nhóm) |
| Môi trường AWS | AWS Academy Learner Lab · `Account ID: 246409002077` · `us-east-1` · `LabRole` |
| Tổng giờ công xác nhận | **37,50 giờ** (Tuần 1: 9,50 · Tuần 2: 10,00 · Tuần 3: 8,50 · Tuần 4: 9,50) |
| Kho lưu trữ GitHub | https://github.com/thl1405/BenchmarkAWS_FinalTerm |

---

## 1. Đối chiếu yêu cầu đề tài (Phase 1 Acceptance Mapping)

| Yêu cầu học phần | Kết quả thực tế đã kiểm chứng | Bằng chứng trong kho |
| --- | --- | --- |
| Dịch vụ: S3, Glue, Athena | 3 S3 buckets (BPA 4 cờ, `AES256`, 4 tags), Glue Catalog (`benchmark_formats_db`), 2 Crawlers, 3 Glue Jobs, Athena Workgroup (`benchmark-wg`) | [tuan_1/evidence/](../tuan_1/evidence/) · [tuan_2/evidence/](../tuan_2/evidence/) |
| Dữ liệu ≤ 10 GB; Workgroup có scan-size limit | Dữ liệu chính `5.000.000` dòng = `375,48 MiB` CSV (khung `300 MB – 1 GB`); Workgroup bật `EnforceWorkGroupConfiguration = true`, giới hạn `1 GiB` (Tuần 1–2) → `2 GiB` (Tuần 3–4) | [raw_v3_head_object.json](../tuan_3/evidence/raw_v3_head_object.json) · [security_audit_snapshot.json](../tuan_3/evidence/security_audit_snapshot.json) |
| ≥ 5 định dạng × 3 kiểu nén | `CSV`, `JSON`, `Parquet`, `ORC`, `Avro` × 3 kiểu nén = `15` tổ hợp + `3` biến thể phân vùng + `3` layout file size | [s3_storage_5m_benchmark.csv](../tuan_3/results/s3_storage_5m_benchmark.csv) · [file_size_storage.csv](../tuan_4/results/file_size_storage.csv) |
| Glue jobs chuyển đổi | `benchmark-convert-formats-job` (`212s`), `benchmark-convert-formats-5m-job` (`402s`), `benchmark-small-vs-compacted-job` (`118s`) — tất cả `SUCCEEDED`, `G.1X`, 2 workers, `MaxConcurrentRuns = 1` | [glue_5m_job_run_402s.txt](../tuan_4/evidence/glue_5m_job_run_402s.txt) · [glue_w4_file_size_job_run.json](../tuan_4/evidence/glue_w4_file_size_job_run.json) |
| ≥ 8 truy vấn đo thời gian & byte quét | Bộ `8` câu SQL chuẩn chạy chính thức **`312` lượt** (`192` + `30` + `90`) đo Mean, StdDev, `QueryPlanningTime`, `DataScannedInBytes` | [athena_official_8q_3reps_summary.csv](../tuan_4/results/athena_official_8q_3reps_summary.csv) |
| Bảo mật, Tag, CloudWatch & IaC | Block Public Access 4 cờ, `AES256`, `LabRole`, 4 tags; CloudWatch Dashboard có `Datapoints` thật; CloudFormation `benchmark-formats-iac-w3` (`CREATE_COMPLETE` → đã xóa `DELETE_COMPLETE`) | [SECURITY_AUDIT.md](../tuan_3/docs/SECURITY_AUDIT.md) · [cloudwatch_datapoints_snapshot.json](../tuan_4/evidence/cloudwatch_datapoints_snapshot.json) · [cleanup_verification.json](../tuan_4/evidence/cleanup_verification.json) |
| Báo cáo chi phí cuối đợt | AWS Cost Explorer ghi nhận **`0,3661 USD`** (ước tính lũy kế `~0,52 USD` trên quỹ `50,00 USD`) | [COST_REPORT.md](../tuan_4/docs/COST_REPORT.md) |
| Worklog ≥ 8 giờ/tuần | Tổng **37,50 giờ** (`9,50 + 10,00 + 8,50 + 9,50`), Tuần 3–4 ghi chi tiết theo từng phiên | [worklog.csv](../worklog.csv) |

---

## 2. Khuyến nghị lựa chọn định dạng & chiến lược lưu trữ (Recommendations Matrix)

| Kịch bản sử dụng | Cấu hình khuyến nghị | Cơ sở thực nghiệm (5M dòng) |
| --- | --- | --- |
| **Phân tích BI / SQL tương tác trên Athena (khuyến nghị mặc định)** | **`Parquet + Snappy`** (file gộp `32–128 MB`) | Nhanh nhất (`548–703 ms`), giảm `79,4%` S3 (`77,49 MiB`), giảm `96,4%` chi phí quét ở `Q4` (`0,0636 USD / 1.000q` vs `1,7677 USD` của `CSV`) |
| **Lưu trữ lâu dài, ít truy vấn (Archive / Warm Analytics)** | **`Parquet + GZIP`** hoặc **`ORC + ZLIB`** | Nhỏ gọn nhất nhóm columnar (`60,80 MiB`, giảm `83,8%` S3), `Q4` chỉ `12,57 MiB` (`0,0599 USD / 1.000q`) |
| **Truy vấn luôn lọc theo thời gian (Time-series / Logs)** | **`Parquet + Snappy + Partitioned`** (theo cột lọc chính) | `Q5` lọc tháng chỉ quét **`1,04 MiB`** (**giảm `99,72%`** vs `CSV`). *Lưu ý:* tránh over-partitioning vì truy vấn không lọc partition tăng `planning_time` gấp **11,6×** (`777 ms` vs `67 ms`) |
| **Streaming / Trao đổi dữ liệu có Schema Evolution** | **`Avro + Snappy`** (chỉ dùng cho tầng Ingestion) | Binary kèm schema gọn hơn `json_none` (`165,51 MiB` vs `1.186,10 MiB`), nhưng vẫn phải chuyển sang Parquet trước khi phân tích trên Athena |
| **Cần tránh cho phân tích Athena quy mô lớn** | **`JSON (None)`**, **`JSON/CSV (BZIP2)`**, **nhiều file nhỏ** | `JSON (None)` phình `215,9%` (`1.186,10 MiB`); `JSON (BZIP2)` chậm **39,6×** (`25.389 ms`); `200` file nhỏ tăng `+18,2%` S3 và gấp **2×** byte quét ở `Q4` |

---

## 3. Lộ trình mở rộng sang Đề tài lớn (Large-scale Special Topic)

Theo định hướng **Data lake storage and cost optimization**:
- **Phase 1 (Đã hoàn thành — 4 tuần học phần):** Hệ thống benchmark thực nghiệm đầy đủ trên AWS Learner Lab (`5` định dạng × `3` nén, phân vùng, kích thước file, IaC CloudFormation, CloudWatch, Cost Explorer).
- **Phase 2 (Đồ án chuyên ngành / Tự động hóa Compaction):** Triển khai pipeline **Automatic Compaction** dùng EventBridge/Step Functions tự động phát hiện prefix có nhiều file nhỏ (< `16 MB`) và gọi Glue Job gộp lại thành file chuẩn `64–128 MB`, tái sử dụng template `tuan_3/infrastructure/benchmark-stack.json`.
- **Phase 3 (Tiered Storage Lifecycle):** Áp dụng **S3 Lifecycle Policies / Intelligent-Tiering** dựa trên tần suất truy cập từ S3 Storage Class Analysis / Athena access logs để tự động chuyển dữ liệu lạnh sang `S3 Standard-IA` / `Glacier Instant Retrieval`.
- **Hướng nghiên cứu (Research Direction — Query Cost Prediction Models):** Xây dựng mô hình hồi quy / ML dự đoán trước `DataScannedInBytes` và `EngineExecutionTime` từ đặc trưng câu SQL (số cột, vị từ `WHERE`, khóa phân vùng), đặc trưng lưu trữ (định dạng, codec, số file, kích thước trung bình) dựa trên tập dữ liệu thực nghiệm `> 380` lượt chạy đã thu thập trong đồ án này.
