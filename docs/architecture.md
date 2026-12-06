# Kiến trúc hệ thống — Benchmarking Data Formats trên AWS

## 1. Sơ đồ kiến trúc tổng quan

![Sơ đồ kiến trúc hệ thống Benchmarking Data Formats trên AWS](architecture.png)

*Hình 1. Sơ đồ kiến trúc và luồng dữ liệu hệ thống Benchmarking Data Formats trên AWS.*

```mermaid
flowchart LR
    subgraph Source["1. Nguồn dữ liệu (≤ 10 GB)"]
        DS["Dataset gốc (CSV / JSON)"]
    end

    subgraph Storage["2. Amazon S3 (us-east-1, Tagged)"]
        S3Raw["S3 Raw Bucket<br/>raw/"]
        S3Proc["S3 Processed Bucket<br/>5 Formats × 3 Compressions<br/>(Partitioned & Non-partitioned)"]
        S3Res["S3 Athena Results Bucket<br/>athena-results/"]
    end

    subgraph CatalogETL["3. AWS Glue (LabRole)"]
        Crawler["Glue Crawler"]
        Catalog["Glue Data Catalog<br/>(benchmark_formats_db)"]
        GlueJob["Glue ETL Jobs<br/>(PySpark Conversion)"]
    end

    subgraph Query["4. Amazon Athena"]
        WG["Athena Workgroup<br/>(benchmark-wg)<br/>Scan-size Limit"]
        Queries["≥ 8 Benchmark Queries<br/>(Scan, Filter, Join, Agg)"]
    end

    subgraph Output["5. Kết quả & Giám sát"]
        Metrics["Execution Time & Data Scanned<br/>(CSV / Charts / Cost)"]
        CW["CloudWatch Logs / Metrics"]
    end

    DS --> S3Raw
    S3Raw --> Crawler
    S3Raw --> GlueJob
    Crawler --> Catalog
    GlueJob --> S3Proc
    S3Proc --> Catalog
    Catalog --> Queries
    WG --> Queries
    Queries --> S3Res
    Queries --> Metrics
    GlueJob --> CW
    WG --> CW
```

## 2. Vai trò từng dịch vụ AWS

| Dịch vụ | Vai trò trong đồ án | Cấu hình nền tảng Tuần 1 |
| --- | --- | --- |
| **Amazon S3** | Lưu trữ dữ liệu thô (`raw`), dữ liệu đã chuyển đổi theo 5 định dạng × 3 kiểu nén (`processed`), và kết quả truy vấn Athena (`athena-results`) | 3 bucket riêng biệt tại `us-east-1`, bật Block Public Access, gắn tag `Project` & `Owner` |
| **AWS Glue** | `Glue Data Catalog` quản lý metadata/schema bảng cho từng định dạng; `Glue ETL Jobs` (Tuần 2) đọc raw và ghi ra CSV, JSON, Parquet, ORC, Avro với các kiểu nén | Tạo database `benchmark_formats_db`; sử dụng `LabRole` |
| **Amazon Athena** | Thực thi truy vấn SQL trực tiếp trên dữ liệu S3 thông qua Glue Catalog, ghi nhận `EngineExecutionTimeInMillis` và `DataScannedInBytes` | Tạo Workgroup `benchmark-wg` có `BytesScannedCutoffPerQuery` (giới hạn dung lượng quét mỗi truy vấn) |

## 3. Ràng buộc AWS Learner Lab

- Chỉ triển khai tài nguyên tại vùng `us-east-1` (hoặc `us-west-2`).
- Sử dụng `LabRole` / `LabInstanceProfile` có sẵn; **không** tạo IAM user hoặc IAM role mới.
- Toàn bộ tài nguyên đều gắn tag `Project=BenchmarkDataFormats` và `Owner=24110275`.
- Không lưu dữ liệu vượt quá 10 GB; bật giới hạn scan-size trên Athena Workgroup để kiểm soát chi phí.
