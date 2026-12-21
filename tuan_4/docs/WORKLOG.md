# Nhật ký công việc theo phiên Tuần 4 (21/12/2026 – 01/01/2027)

- **Sinh viên thực hiện:** Trần Hữu Lộc (`24110275`)
- **Lớp học phần:** `261CLCO332779_04`
- **Tổng thời gian Tuần 4:** **9,50 giờ** (ghi nhận chi tiết theo 4 phiên, đạt mức tối thiểu ≥ 8 giờ/tuần/sinh viên)

## Bảng nhật ký theo từng phiên làm việc

| Phiên | Ngày | Bắt đầu | Kết thúc | Số giờ | Nội dung thực hiện | Minh chứng kiểm chứng |
| :-: | --- | :-: | :-: | ---: | --- | --- |
| `S01` | 21/12/2026 | 08:00 | 10:00 | 2,00 | Trích xuất output `aws glue get-job-run` xác thực `402 giây` (`804,0 DPUSeconds`); chạy `benchmark-small-vs-compacted-job` (`118s` `SUCCEEDED`) tạo 3 layout `small_200`, `medium_16`, `compacted_2` | [glue_5m_job_run_402s.txt](../evidence/glue_5m_job_run_402s.txt) · [small_vs_compacted_job.py](../glue/small_vs_compacted_job.py) |
| `S02` | 21/12/2026 | 10:15 | 13:15 | 3,00 | Chạy benchmark chính thức `312` truy vấn Athena (`192 + 30 + 90`), tính Mean/StdDev, `QueryPlanningTime`, chi phí / 1.000 truy vấn và xuất 5 biểu đồ PNG | [02_official_benchmarks.py](../scripts/02_official_benchmarks.py) · [tuan_4/results/](../results/) |
| `S03` | 21/12/2026 | 14:00 | 16:30 | 2,50 | Thu thập CloudWatch `Datapoints` thật (dải 72h), xuất Cost Explorer, xóa stack test `benchmark-formats-iac-w3` (`DELETE_COMPLETE`) và kiểm chứng zero idle compute | [cloudwatch_datapoints_snapshot.json](../evidence/cloudwatch_datapoints_snapshot.json) · [cost_explorer_snapshot.json](../evidence/cost_explorer_snapshot.json) · [cleanup_verification.json](../evidence/cleanup_verification.json) |
| `S04` | 21/12/2026 | 16:45 | 18:45 | 2,00 | Hoàn thiện báo cáo Tuần 4, Cost Report, Session Checklist, Báo cáo tổng kết toàn đồ án, worklog toàn khóa (37,50 giờ) và kịch bản video demo | [FINAL_REPORT.md](FINAL_REPORT.md) · [COST_REPORT.md](COST_REPORT.md) · [FINAL_PROJECT_REPORT.md](../../docs/FINAL_PROJECT_REPORT.md) |
| | **Tổng cộng** | | | **9,50** | | |
