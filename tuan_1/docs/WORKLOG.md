# Nhật ký công việc Tuần 1 (04/12/2026 – 11/12/2026)

- **Sinh viên thực hiện:** Trần Hữu Lộc (`24110275`)
- **Vai trò:** Trưởng nhóm
- **Tổng thời gian Tuần 1:** **8,5 giờ** (đạt yêu cầu tối thiểu ≥ 8 giờ/tuần/sinh viên)

## Bảng đầu việc chi tiết

| STT | Đầu việc | Mô tả thực hiện | Sản phẩm / Minh chứng | Thời lượng (giờ) |
| :-: | --- | --- | --- | ---: |
| 1 | Nghiên cứu dịch vụ & yêu cầu đề tài | Tìm hiểu S3, Glue Data Catalog/ETL, Athena Workgroup, giới hạn scan-size và ma trận nén hỗ trợ cho CSV, JSON, Parquet, ORC, Avro | [FINAL_REPORT.md](FINAL_REPORT.md) | 2.5 |
| 2 | Thiết kế kiến trúc & vẽ sơ đồ | Thiết kế luồng dữ liệu từ Raw S3 → Glue → Processed S3 → Athena → Metrics; vẽ sơ đồ kiến trúc | [docs/architecture.md](../../docs/architecture.md) | 2.0 |
| 3 | Dựng hạ tầng nền tảng & gắn Tag | Viết script PowerShell/AWS CLI tạo 3 S3 buckets, Glue Database, Athena Workgroup (scan-size limit 1 GB), gắn tag `Project` & `Owner` trên `us-east-1` | [scripts/](../scripts/) · [evidence/](../evidence/README.md) | 2.5 |
| 4 | Tổng hợp hồ sơ & báo cáo Tuần 1 | Hoàn thiện README, báo cáo kỹ thuật, worklog CSV và rà soát minh chứng nộp Tuần 1 | [tuan_1/README.md](../README.md) · [worklog.csv](../worklog.csv) | 1.5 |
| | **Tổng cộng** | | | **8.5** |
