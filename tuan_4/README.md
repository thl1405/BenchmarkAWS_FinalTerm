# Tuần 4: Benchmark chính thức, Small vs Compacted, Chi phí & Dọn dẹp — Đo lường hiệu năng định dạng dữ liệu trên AWS (Data & Analytics)

Trần Hữu Lộc (`24110275`), lớp `261CLCO332779_04`, học phần Cloud Computing – Đợt 2, HK1 2026–2027. GVHD: ThS. Huỳnh Xuân Phụng.

[Tổng quan dự án](../README.md) · [Báo cáo tổng kết toàn đồ án](../docs/FINAL_PROJECT_REPORT.md) · [Báo cáo kỹ thuật Tuần 4](docs/FINAL_REPORT.md) · [Chi phí Cost Explorer](docs/COST_REPORT.md) · [Checklist dọn dẹp](docs/SESSION_CHECKLIST.md) · [Worklog theo phiên](docs/WORKLOG.md)

## Mục tiêu và phần đã thực hiện

Tuần 4 hoàn tất thực nghiệm cuối kỳ và giải quyết đầy đủ 3 mục Thầy giao từ nhận xét Tuần 3 trên **AWS Learner Lab** (`Account ID: 246409002077`, `us-east-1`, `LabRole`):

| Hạng mục | Kết quả kiểm chứng | Hồ sơ đối chiếu |
| --- | --- | --- |
| Bằng chứng `402 giây` của ETL 5M (III.2) | Output trực tiếp `aws glue get-job-run`: `ExecutionTime: 402 seconds`, `DPUSeconds: 804.0`, `SUCCEEDED` | [glue_5m_job_run_402s.txt](evidence/glue_5m_job_run_402s.txt) · [JSON](evidence/glue_5m_job_run_402s.json) |
| CloudWatch có `Datapoints` thật (III.1) | **6** `Datapoints` `EngineExecutionTime`, **6** `Datapoints` `ProcessedBytes`, **2** `Datapoints` Glue tasks | [cloudwatch_datapoints_snapshot.json](evidence/cloudwatch_datapoints_snapshot.json) |
| Benchmark chính thức (lặp nhiều lượt) | **192** truy vấn (`8` biến thể × `8` câu SQL × `3` reps) + **30** truy vấn quét codec nén (`Q2`, `Q4`) | [official_summary.csv](results/athena_official_8q_3reps_summary.csv) · [compression_sweep.csv](results/athena_compression_sweep_summary.csv) |
| Small Files vs Compacted (`file_size`) | `benchmark-small-vs-compacted-job` (`118s` `SUCCEEDED`); **90** truy vấn (`3` layout × `6` câu × `5` reps); `compacted_2` giảm **49,95%** byte quét ở `Q4` | [file_size_storage.csv](results/file_size_storage.csv) · [small_vs_compacted.csv](results/athena_small_vs_compacted_summary.csv) |
| Chi phí Cost Explorer & FinOps | Đã ghi nhận **`0,3661 USD`** (ước tính lũy kế `~0,52 USD` / `50,00 USD`) | [COST_REPORT.md](docs/COST_REPORT.md) · [cost_explorer_snapshot.json](evidence/cost_explorer_snapshot.json) |
| Dọn stack test & kiểm chứng | Đã xóa `benchmark-formats-iac-w3` (`DELETE_COMPLETE`); `0` EC2/RDS/Glue đang chạy | [SESSION_CHECKLIST.md](docs/SESSION_CHECKLIST.md) · [cleanup_verification.json](evidence/cleanup_verification.json) |

## Nhật ký theo phiên Tuần 4 (`9,50 giờ`)

| Phiên | Ngày | Thời gian | Số giờ | Công việc chính |
| :-: | --- | :-: | ---: | --- |
| `S01` | 21/12/2026 | 08:00 – 10:00 | 2,00 | Xác thực `aws glue get-job-run` `402s` & chạy `benchmark-small-vs-compacted-job` (`118s`) |
| `S02` | 21/12/2026 | 10:15 – 13:15 | 3,00 | Chạy benchmark chính thức `312` truy vấn Athena (`192 + 30 + 90`) & xuất 5 biểu đồ PNG |
| `S03` | 21/12/2026 | 14:00 – 16:30 | 2,50 | Thu thập CloudWatch `Datapoints`, Cost Explorer, xóa stack test `benchmark-formats-iac-w3` |
| `S04` | 21/12/2026 | 16:45 – 18:45 | 2,00 | Viết báo cáo Tuần 4, Cost Report, Báo cáo tổng kết toàn khóa & kịch bản video demo |
| | **Tổng cộng** | | **9,50** | |

## Biểu đồ kết quả chính Tuần 4

![Thời gian thực thi trung bình và độ lệch chuẩn](results/charts/01_official_exec_time_mean_std.png)

*Hình 1. Thời gian thực thi engine trung bình ± độ lệch chuẩn (ms) trên 8 truy vấn chính thức (5.000.000 dòng, 3 lượt lặp).*

![So sánh hiệu năng Small vs Compacted](results/charts/04_small_vs_compacted_parquet.png)

*Hình 2. So sánh tổng thời gian thực thi và Query Planning Time giữa `small_200`, `medium_16` và `compacted_2` (5 lượt lặp).*

![So sánh codec nén trên Q4](results/charts/05_compression_codec_q4.png)

*Hình 3. Thời gian thực thi và dung lượng quét giữa toàn bộ các codec nén trên `Q4_Filter_Category` (3 lượt lặp).*

## Liên kết minh chứng

- **Báo cáo tổng kết toàn đồ án:** [docs/FINAL_PROJECT_REPORT.md](../docs/FINAL_PROJECT_REPORT.md)
- **Báo cáo kỹ thuật Tuần 4:** [tuan_4/docs/FINAL_REPORT.md](docs/FINAL_REPORT.md)
- **Báo cáo Chi phí Cost Explorer:** [tuan_4/docs/COST_REPORT.md](docs/COST_REPORT.md)
- **Checklist Dọn dẹp:** [tuan_4/docs/SESSION_CHECKLIST.md](docs/SESSION_CHECKLIST.md)
- **Mã nguồn Glue & Benchmark Tuần 4:** [tuan_4/glue/small_vs_compacted_job.py](glue/small_vs_compacted_job.py) · [tuan_4/scripts/](scripts/)
- **CSV & 5 biểu đồ Tuần 4:** [tuan_4/results/](results/)
- **Evidence JSON/TXT + 5 ảnh Console (`402s`, `Datapoints`, `Cost Explorer`, `Cleanup`, `v4/file_size`):** [tuan_4/evidence/](evidence/) · [evidence/README.md](evidence/README.md)
- **Nhật ký theo phiên (9,50 giờ):** [tuan_4/docs/WORKLOG.md](docs/WORKLOG.md) · [tuan_4/worklog.csv](worklog.csv)
