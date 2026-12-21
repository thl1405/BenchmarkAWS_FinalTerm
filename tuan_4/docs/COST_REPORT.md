# Báo cáo Chi phí AWS Cost Explorer & Tối ưu FinOps (Tuần 4)

- **Thời điểm truy xuất:** `2026-12-21 21:28:30 +07:00`
- **AWS Account ID:** `246409002077` · **Ngân sách Learner Lab:** `50,00 USD`
- **Nguồn đối chiếu:** [cost_explorer_snapshot.json](../evidence/cost_explorer_snapshot.json)

## 1. Chi phí thực tế ghi nhận trên AWS Cost Explorer (`2026-12-01` → `2026-12-21`)

| Dịch vụ AWS | `UnblendedCost` (USD) | Ghi chú |
| --- | ---: | --- |
| **AWS Glue** | 0,2550 | Gồm crawler và các job ETL `2M` (`212s`), `5M` (`402s`) |
| **Amazon Athena** | 0,0501 | Dữ liệu quét Tuần 1–3 đã đồng bộ hóa đơn (`0,010025` TB) |
| **Amazon CloudWatch** | 0,0423 | Continuous logs của Glue và Dashboard metrics |
| **Amazon S3** | 0,0186 | Lưu trữ `raw`, `processed` (`v2`, `v3`), `athena-results` |
| **AWS CloudFormation / Lambda / SNS / Tax** | 0,0000 | Trong hạn mức miễn phí / dịch vụ mặc định lab |
| **Tổng cộng đã ghi nhận (`Estimated: true`)** | **0,3661** | Chiếm **0,73%** ngân sách `50,00 USD` |

> [!NOTE]
> Dữ liệu AWS Cost Explorer thường có độ trễ cập nhật từ 8 đến 24 giờ. Các lượt chạy bổ sung trong ngày `21/12/2026` (`benchmark-small-vs-compacted-job` `118s × 2 DPU = 236 DPU-s ≈ 0,029 USD` và `312` truy vấn Athena `≈ 0,12 USD`) ước tính cộng thêm khoảng **0,15 USD**, đưa tổng chi phí lũy kế toàn khóa ước tính khoảng **0,52 USD** (~**1,04%** quỹ `50,00 USD`).

## 2. So sánh chi phí ước tính trên 1.000 truy vấn (`5 USD/TiB`, tối thiểu 10 MiB/truy vấn)

Từ [athena_official_8q_3reps_summary.csv](../results/athena_official_8q_3reps_summary.csv) và [athena_compression_sweep_summary.csv](../results/athena_compression_sweep_summary.csv):

| Biến thể | `Q2_Single_Col_Sum` (USD / 1.000q) | `Q4_Filter_Category` (USD / 1.000q) | `Q5_Partition_Month` (USD / 1.000q) | Mức giảm vs `CSV (None)` ở `Q4` |
| --- | ---: | ---: | ---: | ---: |
| `CSV (None)` | 1,7677 | 1,7677 | 1,7677 | Baseline |
| `Avro (Snappy)` | 0,7899 | 0,7899 | 0,7899 | −55,31% |
| `JSON (GZIP)` | 0,5725 | 0,5725 | 0,5725 | −67,61% |
| `CSV (GZIP)` | 0,4534 | 0,4534 | 0,4534 | −74,35% |
| `ORC (Snappy)` | 0,1125 | 0,1227 | 0,1591 | −93,06% |
| `Parquet (Snappy)` | 0,1123 | 0,0636 | 0,1353 | −96,40% |
| `Parquet (GZIP)` | 0,0749 | **0,0599** | 0,0954 | **−96,61%** |
| `Parquet (Snappy + Part)` | 0,1123 | 0,0794 | **0,0477** | −95,51% (`Q5`: **−97,30%**) |

## 3. Dự toán quy mô lớn (1 TB dữ liệu phân tích, 10.000 truy vấn lọc cột/tháng)

- Nếu lưu ở **`CSV (None)`**: chi phí lưu trữ `~23 USD/tháng` + chi phí quét `10.000 × 1 TB × 5 USD = 50.000 USD`!
- Nếu chuyển sang **`Parquet (Snappy) + Partitioning`** (giả định giảm `96%` dung lượng quét cho truy vấn phân tích cột/phân vùng): chi phí lưu trữ `~4,6 USD/tháng` + chi phí quét chỉ còn **`~2.000 USD`** (tiết kiệm **`~48.000 USD`**!).

## 4. Khuyến nghị tối ưu FinOps đã áp dụng

1. Luôn dùng **Athena Workgroup** bật `EnforceWorkGroupConfiguration = true` và `BytesScannedCutoffPerQuery` (`1–2 GiB`).
2. Ưu tiên **`Parquet + Snappy`** (hoặc `Parquet + GZIP` cho dữ liệu ít truy cập) và chỉ partition theo cột hay dùng trong `WHERE` để tránh overhead planning (`777 ms` khi đọc xuyên 24 phân vùng ở `Q2`).
3. Giới hạn Glue ETL ở **`2 workers (G.1X)`** và **`MaxConcurrentRuns = 1`**, chạy gộp file định kỳ tránh *small files* (`small_200` làm phình dung lượng `+18,2%` và tăng gấp đôi dữ liệu quét ở `Q4`).
4. Xóa ngay các stack CloudFormation thử nghiệm sau khi kiểm chứng (`benchmark-formats-iac-w3` -> `DELETE_COMPLETE`).
