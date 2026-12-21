# Báo cáo tiến độ Tuần 4 — Benchmark chính thức, Small vs Compacted, Chi phí & Dọn dẹp

## TÓM TẮT

Tuần 4 hoàn thiện toàn bộ thực nghiệm cuối kỳ và xử lý **100% các góp ý từ nhận xét Tuần 3** trên **AWS Academy Learner Lab** (`Account ID: 246409002077`, `us-east-1`, `LabRole`):
1. **Xác thực `402 giây` của job ETL 5M (III.2):** Lưu trực tiếp output `aws glue get-job-run` tại [glue_5m_job_run_402s.txt](../evidence/glue_5m_job_run_402s.txt) (`ExecutionTime: 402 seconds`, `DPUSeconds: 804.0`, `JobRunState: SUCCEEDED`).
2. **CloudWatch có `Datapoints` thật (III.1):** Snapshot 72 giờ tại [cloudwatch_datapoints_snapshot.json](../evidence/cloudwatch_datapoints_snapshot.json) ghi nhận **`6` Datapoints** `EngineExecutionTime`, **`6` Datapoints** `ProcessedBytes` (`Sum` cao nhất `16,41 GB` trong lượt chạy 192 truy vấn) và **`2` Datapoints** `glue.driver.aggregate.numCompletedTasks`.
3. **Benchmark chính thức lặp nhiều lượt (`312` truy vấn):** Chạy **192** truy vấn chính thức (`8` biến thể × `8` câu SQL × `3` lượt lặp), **30** truy vấn quét codec nén còn lại (`Q2`, `Q4` × `3` lượt) và **90** truy vấn so sánh kích thước tệp (`small_200` vs `medium_16` vs `compacted_2`, `6` câu SQL × `5` lượt).
4. **Chi phí & Dọn dẹp:** Chi phí thực tế ghi nhận trên AWS Cost Explorer (`2026-12-01` → `2026-12-21`) là **`0,3661 USD`** (tổng lũy kế sau lượt chạy 21/12 ước tính **`~0,52 USD`**, ≈ **1,04%** quỹ `50,00 USD`); đã xóa sạch stack test **`benchmark-formats-iac-w3`** (`DELETE_COMPLETE`) và xác nhận `0` EC2/RDS/Glue đang chạy.

Tổng thời gian làm việc Tuần 4 là **9,50 giờ** (4 phiên `S01`–`S04`).

---

## CHƯƠNG 1. KẾT QUẢ BENCHMARK CHÍNH THỨC (8 TRUY VẤN × 3 LƯỢT LẶP)

Tất cả `192` truy vấn (tắt Result Reuse) chạy trên tập `5.000.000` bản ghi (`375,48 MiB` CSV nguồn). Số liệu đầy đủ tại [athena_official_8q_3reps_summary.csv](../results/athena_official_8q_3reps_summary.csv).

| Truy vấn | `CSV (None)` | `CSV (GZIP)` | `JSON (GZIP)` | `Avro (Snappy)` | `ORC (Snappy)` | `Parquet (Snappy)` | `Parquet (GZIP)` | `Parquet (Snappy+Part)` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `Q1_Full_Count` | 1.112±326 ms (`370,72 MiB`) | 1.231±24 ms (`95,08 MiB`) | 1.977±294 ms (`120,06 MiB`) | 1.223±103 ms (`165,66 MiB`) | 767±314 ms (`0,06 MiB`) | **548±138 ms (`0 MiB`)** | 573±56 ms (`0 MiB`) | 963±196 ms (`0 MiB`) |
| `Q2_Single_Col_Sum` | 1.010±167 ms (`370,72 MiB`) | 1.766±152 ms (`95,08 MiB`) | 4.835±264 ms (`120,06 MiB`) | 1.284±141 ms (`165,66 MiB`) | 1.251±352 ms (`23,60 MiB`) | 703±127 ms (`23,55 MiB`) | **672±110 ms (`15,70 MiB`)** | 1.496±468 ms (`23,55 MiB`) |
| `Q4_Filter_Category` | 985±7 ms (`370,72 MiB`) | 1.819±124 ms (`95,08 MiB`) | 4.676±287 ms (`120,06 MiB`) | 1.307±349 ms (`165,66 MiB`) | 1.011±217 ms (`25,74 MiB`) | **641±85 ms (`13,34 MiB`)** | **641±27 ms (`12,57 MiB`)** | 1.129±24 ms (`16,65 MiB`) |
| `Q5_Partition_Month` | 1.028±43 ms (`370,72 MiB`) | 1.934±30 ms (`95,08 MiB`) | 5.230±178 ms (`120,06 MiB`) | 1.163±113 ms (`165,66 MiB`) | 1.007±193 ms (`33,36 MiB`) | 1.604±1.457 ms (`28,38 MiB`) | **807±72 ms (`20,00 MiB`)** | 1.123±233 ms (**`1,04 MiB`**) |
| `Q8_TopN_Sort` | 1.142±69 ms (`370,72 MiB`) | 2.190±318 ms (`95,08 MiB`) | 5.152±74 ms (`120,06 MiB`) | 1.232±133 ms (`165,66 MiB`) | 953±28 ms (`28,11 MiB`) | 659±55 ms (`26,56 MiB`) | **654±14 ms (`18,63 MiB`)** | 1.210±280 ms (`26,57 MiB`) |

![Thời gian thực thi trung bình và độ lệch chuẩn 8 truy vấn](../results/charts/01_official_exec_time_mean_std.png)

*Hình 1.1. Thời gian thực thi engine trung bình ± độ lệch chuẩn (ms) trên 8 truy vấn chính thức (3 lượt lặp, 5.000.000 dòng).*

![Dung lượng quét trung bình 8 truy vấn](../results/charts/02_official_data_scanned_8q.png)

*Hình 1.2. Dung lượng dữ liệu quét trung bình (MiB) trên 8 truy vấn chính thức giữa 8 biến thể.*

![Chi phí ước tính trên 1000 truy vấn Athena](../results/charts/03_estimated_cost_per_1000_queries.png)

*Hình 1.3. Chi phí Athena ước tính (USD / 1.000 truy vấn, đơn giá 5 USD/TiB).*

**Phát hiện nổi bật về Compression Codec (quét `Q4` × 3 lượt):**
- `JSON (BZIP2)` mất tới **`25.389 ms` (~25,4 giây!)** dù chỉ quét `59,97 MiB` — chậm hơn `Parquet (GZIP)` (`641 ms`, `12,57 MiB`) tới **39,6 lần**.
- `CSV (BZIP2)` mất **`5.772 ms`** (`56,47 MiB`), chậm hơn `CSV (None)` (`985 ms`) tới **5,9 lần**.
- `Parquet (GZIP)` đạt mức quét và chi phí thấp nhất cho truy vấn không lọc phân vùng (**`12,57 MiB`**, **`0,0599 USD / 1.000 truy vấn`** — rẻ hơn `CSV None` **29,5 lần**!).

![So sánh các kiểu nén trên Q4](../results/charts/05_compression_codec_q4.png)

*Hình 1.4. So sánh tốc độ và dung lượng quét giữa toàn bộ các codec nén trên câu truy vấn `Q4_Filter_Category` (3 lượt lặp).*

---

## CHƯƠNG 2. THỰC NGHIỆM SMALL FILES VS COMPACTED FILES (PARQUET SNAPPY)

Job `benchmark-small-vs-compacted-job` (`118s`, `SUCCEEDED`) sinh 3 layout Parquet (Snappy) từ cùng tập `5.000.000` dòng (xem [file_size_storage.csv](../results/file_size_storage.csv) và [athena_small_vs_compacted_summary.csv](../results/athena_small_vs_compacted_summary.csv)):

| Layout | Số file | TB / file (KiB) | Tổng S3 (MiB) | `Q1` Total / Planning (ms) | `Q4` Scanned (MiB) | `Q8` Total / Planning (ms) |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| `small_200` | 200 | 464,94 | 90,81 | 1.040,4 / 93,2 | 25,37 | 1.100,4 / 76,0 |
| `medium_16` | 16 | 5.104,74 | 79,76 | 672,0 / 57,4 | 15,53 | 1.130,8 / 100,8 |
| `compacted_2` | 2 | 39.341,69 | **76,84** | 761,6 / 80,8 | **12,70** | **888,4 / 65,8** |

![So sánh hiệu năng Small Files vs Compacted](../results/charts/04_small_vs_compacted_parquet.png)

*Hình 2.1. Tổng thời gian thực thi (ms) và Query Planning Time (ms) giữa `small_200`, `medium_16` và `compacted_2` (5 lượt lặp).*

**Nhận xét:**
- Chia vụn thành `200` file nhỏ làm phình dung lượng S3 **+18,2%** (`90,81 MiB` vs `76,84 MiB`) do lặp 200 Parquet footer.
- Gộp thành `compacted_2` giúp **giảm 49,95% dung lượng quét** ở `Q4` (`12,70 MiB` vs `25,37 MiB`), **giảm 26,8% thời gian chạy** ở `Q1` và **19,3%** ở `Q8`.
- **Bài học về Partitioning Overhead:** Trên `Q2` (không lọc tháng), `Parquet (Snappy+Part)` có **`planning_mean_ms = 777,0 ms`** (cao gấp **11,6 lần** `67,0 ms` của bảng không partition) do Athena phải duyệt metadata cả 24 phân vùng. Vì vậy chỉ nên partition theo cột lọc thường xuyên và tránh chia phân vùng quá nhỏ.

---

## CHƯƠNG 3. KẾT LUẬN, CHI PHÍ & DỌN DẸP

Chi phí thực tế, khuyến nghị FinOps và xác nhận dọn dẹp được trình bày chi tiết tại [COST_REPORT.md](COST_REPORT.md), [SESSION_CHECKLIST.md](SESSION_CHECKLIST.md) và báo cáo tổng kết toàn khóa [docs/FINAL_PROJECT_REPORT.md](../../docs/FINAL_PROJECT_REPORT.md).
