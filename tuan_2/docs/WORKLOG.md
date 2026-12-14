# Nhật ký công việc Tuần 2 (11/12/2026 – 18/12/2026)

- **Sinh viên thực hiện:** Trần Hữu Lộc (`24110275`)
- **Lớp học phần:** `261CLCO332779_04`
- **Tổng thời gian Tuần 2:** **10,0 giờ** (đạt yêu cầu tối thiểu ≥ 8 giờ/tuần/sinh viên)

## Các đầu việc đã ghi nhận

| STT | Đầu việc | Mô tả thực hiện | Sản phẩm kiểm chứng | Thời lượng (giờ) |
| :-: | --- | --- | --- | ---: |
| 1 | Sinh và nạp dữ liệu 2.000.000 dòng | Viết script sinh tập dữ liệu 2.000.000 dòng (`156.646.758 byte`, 24 tháng năm 2024–2025) và upload lên `s3://benchmark-raw-24110275/dataset_v2/csv/` | [01_generate_upload_dataset_v2.py](../scripts/01_generate_upload_dataset_v2.py) · [raw_v2_head_object.json](../evidence/raw_v2_head_object.json) | 1.5 |
| 2 | Cấu hình và chạy Glue Crawler | Tạo và chạy `benchmark-raw-v2-crawler` (dùng `LabRole`, gắn 4 tags) quét bảng thô vào `benchmark_formats_db` | [02_setup_run_glue.ps1](../scripts/02_setup_run_glue.ps1) · [glue_week2_snapshot.json](../evidence/glue_week2_snapshot.json) | 1.5 |
| 3 | Viết và chạy Glue PySpark ETL Job | Xây dựng `convert_formats_job.py` chạy trên Glue 4.0 (`G.1X`, 2 workers, `MaxConcurrentRuns = 1`), chuyển đổi sang 15 biến thể (5 định dạng × 3 nén) và 3 biến thể phân vùng (`SUCCEEDED` trong `212 giây`) | [convert_formats_job.py](../glue/convert_formats_job.py) · [week2_conversion_manifest.json](../evidence/week2_conversion_manifest.json) | 3.5 |
| 4 | Đăng ký 18 bảng và kiểm chứng Athena | Tạo 18 external table (kèm `MSCK REPAIR TABLE` cho 3 bảng phân vùng) và chạy `SELECT COUNT(*)` qua `benchmark-wg`; tất cả 18/18 bảng đạt `SUCCEEDED` với đủ `2.000.000` dòng | [03_register_validate_athena.py](../scripts/03_register_validate_athena.py) · [athena_week2_validation.csv](../results/athena_week2_validation.csv) | 2.0 |
| 5 | Đo dung lượng S3, vẽ biểu đồ & báo cáo | Thống kê dung lượng S3, tỷ lệ nén, xuất 3 biểu đồ PNG và hoàn thiện hồ sơ Tuần 2 | [s3_storage_benchmark.csv](../results/s3_storage_benchmark.csv) · [FINAL_REPORT.md](FINAL_REPORT.md) | 1.5 |
| | **Tổng cộng** | | | **10.0** |
