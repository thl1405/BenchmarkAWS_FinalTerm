# Checklist Quản lý Cuối phiên & Dọn dẹp Tài nguyên (Session Checklist)

- **Thời điểm kiểm chứng:** `2026-12-21 21:28:30 +07:00`
- **Nguồn đối chiếu:** [cleanup_verification.json](../evidence/cleanup_verification.json)

## 1. Hạng mục đã thực hiện và xác nhận

| Hạng mục | Kết quả kiểm chứng | Trạng thái |
| --- | --- | --- |
| Xóa stack CloudFormation test `benchmark-formats-iac-w3` | Đã xóa sạch 3 bucket test + Glue DB test + Workgroup test + Dashboard test (`DELETE_COMPLETE`) | Đạt |
| Kiểm tra EC2 instances đang chạy | `0` instance (`running_ec2_instances: []`) | Đạt |
| Kiểm tra RDS DB instances | `0` instance (`rds_instances: []`) | Đạt |
| Kiểm tra Glue ETL jobs đang chạy | `0` job (`running_glue_jobs: []`) | Đạt |
| Đánh giá rủi ro phát sinh phí chạy nền (`idle_compute_cost_risk`) | `NONE` (toàn bộ tài nguyên còn lại đều là serverless/pay-per-use) | Đạt |

## 2. Tài nguyên giữ lại có chủ đích (để quay video demo live)

- 3 S3 buckets chính: `benchmark-raw-24110275`, `benchmark-processed-24110275`, `benchmark-athena-results-24110275` (chi phí lưu trữ `< 0,02 USD/tháng`).
- Glue Data Catalog database `benchmark_formats_db`, 2 Crawlers và 3 Glue Jobs (ở trạng thái `READY` / `SUCCEEDED`, không tốn phí chờ).
- Athena Workgroup `benchmark-wg` (giới hạn `2 GiB`/truy vấn).
- CloudWatch Dashboard `BenchmarkDataFormats-24110275-Live`.
- *(Stack mặc định `c240753a6036346l18949226t1w246409002077` thuộc nền tảng Vocareum Learner Lab — tuyệt đối không xóa).*

## 3. Dọn dẹp cuối cùng sau khi chấm điểm / quay xong demo

Sau khi hoàn thành quay video demo và bảo vệ hội đồng, chạy script [99_final_cleanup_after_demo.ps1](../scripts/99_final_cleanup_after_demo.ps1) để xóa toàn bộ tài nguyên dự án còn lại, sau đó bấm **`End Lab`** (không bấm `Reset`).
