# Nhật ký công việc Tuần 1 (04/12/2026 – 11/12/2026)

- **Sinh viên thực hiện:** Trần Hữu Lộc (`24110275`)
- **Vai trò:** Trưởng nhóm
- **Tổng thời gian Tuần 1:** **9,5 giờ** (đạt yêu cầu tối thiểu ≥ 8 giờ/tuần/sinh viên)

## Sản phẩm và nguồn đối chiếu

- [Tổng quan dự án](../../README.md) và [Kiến trúc hệ thống](../../docs/architecture.md): sơ đồ kiến trúc PNG, luồng dữ liệu và quy định AWS Learner Lab.
- [Nhật ký CSV Tuần 1](../worklog.csv): tổng giờ theo sinh viên, kèm vai trò và đường dẫn minh chứng.
- [Mã nguồn dựng hạ tầng & chạy baseline](../scripts/): scripts PowerShell (`00_config.ps1` – `03_verify_foundation.ps1`) và Python (`04_draw_architecture.py`, `05_run_week1_baseline.py`).
- [DDL & SQL baseline](../athena/): câu lệnh tạo bảng Glue `raw_orders_baseline` và 5 câu truy vấn mẫu.
- [Kết quả CSV Athena đã lưu](../results/athena_baseline/) và [4 biểu đồ PNG](../results/charts/).
- [Snapshot xác thực AWS](../evidence/aws_foundation_snapshot.json) và [Log thực thi Athena](../evidence/athena_baseline_executions.json).

## Các đầu việc đã ghi nhận

| STT | Đầu việc | Mô tả thực hiện | Sản phẩm kiểm chứng | Thời lượng (giờ) |
| :-: | --- | --- | --- | ---: |
| 1 | Nghiên cứu dịch vụ & yêu cầu đề tài | Tìm hiểu S3, Glue Data Catalog/ETL, Athena Workgroup, giới hạn scan-size, ràng buộc Learner Lab (`LabRole`, `Max Concurrency = 1`) và ma trận 5×3 định dạng/nén | [FINAL_REPORT.md](FINAL_REPORT.md) | 2.5 |
| 2 | Thiết kế kiến trúc & vẽ sơ đồ | Thiết kế luồng dữ liệu S3 Raw → Glue ETL → S3 Processed → Glue Catalog → Athena → Metrics; xuất sơ đồ kiến trúc PNG | [docs/architecture.md](../../docs/architecture.md) · [architecture.png](../../docs/architecture.png) | 2.0 |
| 3 | Dựng hạ tầng AWS & gắn Tag | Triển khai thực tế 3 S3 buckets (BPA, AES256, 4 tags), Glue DB `benchmark_formats_db`, Athena Workgroup `benchmark-wg` (`BytesScannedCutoffPerQuery = 1 GiB`) tại `us-east-1` (`Account 246409002077`) | [scripts/](../scripts/) · [aws_foundation_snapshot.json](../evidence/aws_foundation_snapshot.json) | 2.5 |
| 4 | Chạy baseline CSV & vẽ biểu đồ | Tạo và nạp `50.000` bản ghi (`3.832.196 byte`) lên S3, chạy 1 DDL + 5 query Athena (`SUCCEEDED`), xuất 6 CSV và 4 biểu đồ PNG | [athena_baseline/](../results/athena_baseline/) · [charts/](../results/charts/) | 1.5 |
| 5 | Tổng hợp hồ sơ & báo cáo Tuần 1 | Hoàn thiện README, báo cáo kỹ thuật 5 chương, worklog CSV và chuẩn hóa lịch sử commit | [tuan_1/README.md](../README.md) · [worklog.csv](../worklog.csv) | 1.0 |
| | **Tổng cộng** | | | **9.5** |
