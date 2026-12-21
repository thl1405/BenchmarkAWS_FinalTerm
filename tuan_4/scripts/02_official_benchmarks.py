"""Week 4 Official Benchmarks:
1) 8 queries x 3 reps across 8 core variants (all 5 formats + compression + partitioning) = 192 queries
2) Compression codec sweep (remaining codecs) on Q2 & Q4 x 3 reps = 30 queries
3) File size benchmark: small_200 vs medium_16 vs compacted_2 Parquet (Snappy) on 6 queries x 5 reps = 90 queries
Computes Mean, Sample StdDev (ddof=1), Min, Max, Data Scanned, QueryPlanningTime, Cost per 1,000 queries, and exports crisp charts.
"""

import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REGION = "us-east-1"
PROCESSED_BUCKET = "benchmark-processed-24110275"
GLUE_DB = "benchmark_formats_db"
ATHENA_WG = "benchmark-wg"
ATHENA_USD_PER_TB = 5.0
TB_BYTES = 1024 ** 4  # 1 TiB = 1,099,511,627,776 bytes (AWS Athena bills per TB; using decimal 1e12 or binary TiB noted clearly)
BILLING_TB_BYTES = 1024 ** 4

ROOT_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT_DIR / "tuan_4" / "results"
CHARTS_DIR = RESULTS_DIR / "charts"
EVIDENCE_DIR = ROOT_DIR / "tuan_4" / "evidence"


def run_aws(args):
    proc = subprocess.run(
        ["aws", "--region", REGION] + args,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"AWS CLI failed ({' '.join(args[:4])}): {proc.stderr.strip()}")
    return proc.stdout.strip()


def execute_athena(sql: str, label: str):
    out = run_aws([
        "athena",
        "start-query-execution",
        "--query-string",
        sql,
        "--query-execution-context",
        f"Database={GLUE_DB}",
        "--work-group",
        ATHENA_WG,
        "--output",
        "json",
    ])
    qid = json.loads(out)["QueryExecutionId"]

    for _ in range(120):
        detail = json.loads(run_aws([
            "athena",
            "get-query-execution",
            "--query-execution-id",
            qid,
            "--output",
            "json",
        ]))["QueryExecution"]
        state = detail["Status"]["State"]
        if state in ("SUCCEEDED", "FAILED", "CANCELLED"):
            if state != "SUCCEEDED":
                reason = detail["Status"].get("StateChangeReason", "Unknown")
                raise RuntimeError(f"Athena {label} ({qid}) {state}: {reason}")
            stats = detail.get("Statistics", {})
            return {
                "query_execution_id": qid,
                "state": state,
                "engine_ms": stats.get("EngineExecutionTimeInMillis", 0),
                "total_ms": stats.get("TotalExecutionTimeInMillis", 0),
                "planning_ms": stats.get("QueryPlanningTimeInMillis", 0),
                "queue_ms": stats.get("QueryQueueTimeInMillis", 0),
                "scanned_bytes": stats.get("DataScannedInBytes", 0),
            }
        time.sleep(0.8)
    raise TimeoutError(f"Timed out waiting for Athena {label} ({qid})")


def fetch_scalar_int(qid: str) -> int:
    res = json.loads(run_aws([
        "athena",
        "get-query-results",
        "--query-execution-id",
        qid,
        "--output",
        "json",
    ]))
    return int(res["ResultSet"]["Rows"][1]["Data"][0]["VarCharValue"])


def list_s3_prefix_stats(bucket: str, prefix: str):
    paginator_token = None
    objs = []
    while True:
        cmd = ["s3api", "list-objects-v2", "--bucket", bucket, "--prefix", prefix, "--output", "json"]
        if paginator_token:
            cmd.extend(["--continuation-token", paginator_token])
        data = json.loads(run_aws(cmd))
        for o in data.get("Contents", []):
            if o["Size"] > 0 and not o["Key"].endswith("_SUCCESS"):
                objs.append(o)
        if data.get("IsTruncated"):
            paginator_token = data.get("NextContinuationToken")
        else:
            break
    sizes = [o["Size"] for o in objs]
    return len(sizes), sum(sizes), (round(float(np.mean(sizes)), 2) if sizes else 0.0)


def build_8_queries(tbl: str) -> list[tuple[str, str, str]]:
    return [
        ("Q1_Full_Count", "Metadata / Full Count", f"SELECT COUNT(*) AS cnt FROM {GLUE_DB}.{tbl};"),
        ("Q2_Single_Col_Sum", "Column Pruning (1 col)", f"SELECT ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl};"),
        ("Q3_GroupBy_Category", "Aggregation (category)", f"SELECT category, COUNT(*) AS cnt, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY category;"),
        ("Q4_Filter_Category", "Predicate Pushdown", f"SELECT COUNT(*) AS cnt, ROUND(AVG(unit_price), 2) AS avg_p FROM {GLUE_DB}.{tbl} WHERE category = 'Electronics';"),
        ("Q5_Partition_Month", "Partition Pruning (2025-12)", f"SELECT region, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} WHERE order_year = 2025 AND order_month = 12 GROUP BY region;"),
        ("Q6_Multi_Dim_GroupBy", "Multi-col GroupBy", f"SELECT region, customer_tier, COUNT(*) AS cnt, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY region, customer_tier;"),
        ("Q7_Range_Filter", "Range Filter (>2500)", f"SELECT COUNT(*) AS cnt, ROUND(MAX(total_amount), 2) AS max_amt FROM {GLUE_DB}.{tbl} WHERE total_amount > 2500.0;"),
        ("Q8_TopN_Sort", "Top-N Sort", f"SELECT payment_method, category, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY payment_method, category ORDER BY rev DESC LIMIT 10;"),
    ]


def summarize_runs(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    agg = df.groupby(group_cols, as_index=False).agg(
        runs=("engine_ms", "count"),
        engine_mean_ms=("engine_ms", "mean"),
        engine_std_ms=("engine_ms", lambda s: float(s.std(ddof=1)) if len(s) > 1 else 0.0),
        engine_min_ms=("engine_ms", "min"),
        engine_max_ms=("engine_ms", "max"),
        total_mean_ms=("total_ms", "mean"),
        planning_mean_ms=("planning_ms", "mean"),
        scanned_mean_bytes=("scanned_bytes", "mean"),
        scanned_std_bytes=("scanned_bytes", lambda s: float(s.std(ddof=1)) if len(s) > 1 else 0.0),
    )
    agg["engine_mean_ms"] = agg["engine_mean_ms"].round(2)
    agg["engine_std_ms"] = agg["engine_std_ms"].round(2)
    agg["total_mean_ms"] = agg["total_mean_ms"].round(2)
    agg["planning_mean_ms"] = agg["planning_mean_ms"].round(2)
    agg["scanned_mean_mib"] = (agg["scanned_mean_bytes"] / (1024 * 1024)).round(4)
    # Athena charges $5/TB with 10 MB minimum per DML query
    min_billable = 10 * 1024 * 1024
    billable = np.where(agg["scanned_mean_bytes"] == 0, 0, np.maximum(agg["scanned_mean_bytes"], min_billable))
    agg["est_cost_usd_per_1000q"] = np.round((billable / BILLING_TB_BYTES) * ATHENA_USD_PER_TB * 1000.0, 4)
    return agg


def generate_charts(df_sum: pd.DataFrame, df_sweep_sum: pd.DataFrame, df_fs_sum: pd.DataFrame, df_fs_storage: pd.DataFrame):
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.edgecolor": "#CBD5E1"})

    # 1. Official 8Q Mean Engine Time (with StdDev error bars) across 8 core variants
    piv_mean = df_sum.pivot(index="query_id", columns="variant_label", values="engine_mean_ms")
    piv_std = df_sum.pivot(index="query_id", columns="variant_label", values="engine_std_ms")
    ax = piv_mean.plot(kind="bar", yerr=piv_std, capsize=2, figsize=(13.5, 5.8), width=0.82, error_kw={"elinewidth": 0.9})
    ax.set_title("Official Benchmark (5M Rows, 3 Reps): Mean Engine Time ± StdDev (ms)", fontsize=12.5, fontweight="bold")
    ax.set_ylabel("Engine Execution Time (ms)")
    ax.set_xlabel("Benchmark Query")
    ax.tick_params(axis="x", rotation=22)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(title="Format Variant", fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_official_exec_time_mean_std.png")
    plt.close()

    # 2. Official 8Q Data Scanned (MiB)
    piv_scan = df_sum.pivot(index="query_id", columns="variant_label", values="scanned_mean_mib")
    ax = piv_scan.plot(kind="bar", figsize=(13.5, 5.6), width=0.82)
    ax.set_title("Official Benchmark (5M Rows, 3 Reps): Mean Data Scanned (MiB)", fontsize=12.5, fontweight="bold")
    ax.set_ylabel("Data Scanned (MiB)")
    ax.set_xlabel("Benchmark Query")
    ax.tick_params(axis="x", rotation=22)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(title="Format Variant", fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_official_data_scanned_8q.png")
    plt.close()

    # 3. Estimated Cost per 1,000 Queries (USD) on Q2, Q4, Q5
    sub_cost = df_sum[df_sum["query_id"].isin(["Q2_Single_Col_Sum", "Q4_Filter_Category", "Q5_Partition_Month"])]
    piv_cost = sub_cost.pivot(index="variant_label", columns="query_id", values="est_cost_usd_per_1000q")
    ax = piv_cost.plot(kind="barh", figsize=(11.0, 5.4), width=0.75)
    ax.set_title("Estimated Athena Cost per 1,000 Queries (USD, at 5 USD/TiB)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Estimated Cost (USD / 1,000 queries)")
    ax.set_ylabel("")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.legend(title="Query", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_estimated_cost_per_1000_queries.png")
    plt.close()

    # 4. File Size Benchmark: small_200 vs medium_16 vs compacted_2 (Mean Total Time + Planning Time)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.2))
    piv_fs_tot = df_fs_sum.pivot(index="query_id", columns="layout", values="total_mean_ms")[["small_200", "medium_16", "compacted_2"]]
    piv_fs_tot.plot(kind="bar", ax=ax1, width=0.76, color=["#DC2626", "#F59E0B", "#16A34A"])
    ax1.set_title("Total Execution Time (ms): Small vs Compacted", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Mean Total Time (ms)")
    ax1.set_xlabel("")
    ax1.tick_params(axis="x", rotation=22)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    piv_fs_plan = df_fs_sum.pivot(index="query_id", columns="layout", values="planning_mean_ms")[["small_200", "medium_16", "compacted_2"]]
    piv_fs_plan.plot(kind="bar", ax=ax2, width=0.76, color=["#DC2626", "#F59E0B", "#16A34A"])
    ax2.set_title("Query Planning Time (ms): S3 LIST & Footer Overhead", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Mean Planning Time (ms)")
    ax2.set_xlabel("")
    ax2.tick_params(axis="x", rotation=22)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "04_small_vs_compacted_parquet.png")
    plt.close(fig)

    # 5. Compression Codec Sweep on Q4_Filter_Category (Time vs Scan)
    q4_sw = df_sweep_sum[df_sweep_sum["query_id"] == "Q4_Filter_Category"].sort_values("engine_mean_ms")
    fig, ax = plt.subplots(figsize=(10.5, 5.0))
    bars = ax.barh(q4_sw["variant_label"], q4_sw["engine_mean_ms"], xerr=q4_sw["engine_std_ms"], capsize=3, color="#2563EB")
    ax.set_title("Compression Codec Comparison on Q4 (5M Rows, 3 Reps): Engine Time (ms)", fontsize=11.5, fontweight="bold")
    ax.set_xlabel("Mean Engine Execution Time (ms)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b, mib in zip(bars, q4_sw["scanned_mean_mib"]):
        ax.text(b.get_width() + 80, b.get_y() + b.get_height() / 2, f"{b.get_width():.0f} ms ({mib:.1f} MiB)", va="center", fontsize=8)
    ax.set_xlim(0, q4_sw["engine_mean_ms"].max() * 1.28)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "05_compression_codec_q4.png")
    plt.close(fig)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # Step A: Download file-size manifest, register 3 Parquet layouts & validate 5M rows
    fs_manifest_local = EVIDENCE_DIR / "week4_file_size_manifest.json"
    run_aws([
        "s3", "cp",
        f"s3://{PROCESSED_BUCKET}/_metadata/week4_file_size_manifest.json",
        str(fs_manifest_local),
    ])
    fs_manifest = json.loads(fs_manifest_local.read_text(encoding="utf-8"))

    fs_storage_rows = []
    for item in fs_manifest["layouts"]:
        layout = item["layout"]
        s3_uri = item["s3_uri"]
        tbl = f"orders_w4_parquet_{layout}"
        prefix = s3_uri.replace(f"s3://{PROCESSED_BUCKET}/", "")
        obj_count, total_bytes, avg_bytes = list_s3_prefix_stats(PROCESSED_BUCKET, prefix)

        ddl = f"""
        CREATE EXTERNAL TABLE IF NOT EXISTS {GLUE_DB}.{tbl} (
            order_id BIGINT,
            order_date STRING,
            order_year INT,
            order_month INT,
            region STRING,
            category STRING,
            payment_method STRING,
            quantity INT,
            unit_price DOUBLE,
            discount_rate DOUBLE,
            total_amount DOUBLE,
            customer_tier STRING
        )
        STORED AS PARQUET
        LOCATION '{s3_uri}';
        """
        execute_athena(ddl, f"ddl_{tbl}")
        cnt_meta = execute_athena(f"SELECT COUNT(*) FROM {GLUE_DB}.{tbl};", f"val_{tbl}")
        obs_rows = fetch_scalar_int(cnt_meta["query_execution_id"])
        fs_storage_rows.append({
            "layout": layout,
            "table_name": tbl,
            "object_count": obj_count,
            "total_bytes": total_bytes,
            "total_mib": round(total_bytes / (1024 * 1024), 2),
            "avg_file_kib": round(avg_bytes / 1024, 2),
            "observed_rows": obs_rows,
            "matches_5m": obs_rows == fs_manifest["total_rows"],
            "glue_write_seconds": item["write_seconds"],
            "s3_uri": s3_uri,
        })
        print(f"File-size table {tbl}: files={obj_count}, avg={avg_bytes/1024:.1f} KiB, rows={obs_rows:,}")

    df_fs_storage = pd.DataFrame(fs_storage_rows)
    df_fs_storage.to_csv(RESULTS_DIR / "file_size_storage.csv", index=False)

    # Step B: Official 8 queries x 3 reps across 8 core variants (192 queries)
    core_variants = [
        ("orders_w3_csv_none", "CSV (None)"),
        ("orders_w3_csv_gzip", "CSV (GZIP)"),
        ("orders_w3_json_gzip", "JSON (GZIP)"),
        ("orders_w3_avro_snappy", "Avro (Snappy)"),
        ("orders_w3_orc_snappy", "ORC (Snappy)"),
        ("orders_w3_parquet_snappy", "Parquet (Snappy)"),
        ("orders_w3_parquet_gzip", "Parquet (GZIP)"),
        ("orders_w3_part_parquet_snappy", "Parquet (Snappy+Part)"),
    ]

    def run_single(task):
        tbl, label, q_id, q_type, sql, rep = task
        m = execute_athena(sql, f"{tbl}_{q_id}_r{rep}")
        return {
            "table_name": tbl,
            "variant_label": label,
            "query_id": q_id,
            "query_type": q_type,
            "rep": rep,
            **m,
        }

    tasks_official = []
    for rep in (1, 2, 3):
        for tbl, label in core_variants:
            for q_id, q_type, sql in build_8_queries(tbl):
                tasks_official.append((tbl, label, q_id, q_type, sql, rep))

    print(f">>> Running {len(tasks_official)} official benchmark queries (8 variants x 8 queries x 3 reps)...")
    official_rows = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for i, res in enumerate(ex.map(run_single, tasks_official), 1):
            official_rows.append(res)
            if i % 24 == 0 or i == len(tasks_official):
                print(f"    Official progress: {i}/{len(tasks_official)}")

    df_off = pd.DataFrame(official_rows)
    df_off.to_csv(RESULTS_DIR / "athena_official_8q_3reps_raw.csv", index=False)
    df_off_sum = summarize_runs(df_off, ["table_name", "variant_label", "query_id", "query_type"])
    df_off_sum.to_csv(RESULTS_DIR / "athena_official_8q_3reps_summary.csv", index=False)

    # Step C: Compression codec sweep (Q2 & Q4 x 3 reps across all extra codecs)
    sweep_variants = [
        ("orders_w3_csv_bzip2", "CSV (BZIP2)"),
        ("orders_w3_json_bzip2", "JSON (BZIP2)"),
        ("orders_w3_parquet_none", "Parquet (None)"),
        ("orders_w3_orc_zlib", "ORC (ZLIB)"),
        ("orders_w3_avro_deflate", "Avro (DEFLATE)"),
    ]
    tasks_sweep = []
    for rep in (1, 2, 3):
        for tbl, label in sweep_variants:
            for q_id, q_type, sql in build_8_queries(tbl):
                if q_id in ("Q2_Single_Col_Sum", "Q4_Filter_Category"):
                    tasks_sweep.append((tbl, label, q_id, q_type, sql, rep))

    print(f">>> Running {len(tasks_sweep)} compression codec sweep queries...")
    sweep_rows = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(run_single, tasks_sweep):
            sweep_rows.append(res)
    df_sw = pd.DataFrame(sweep_rows)
    df_sw.to_csv(RESULTS_DIR / "athena_compression_sweep_raw.csv", index=False)
    # Combine with Q2/Q4 from official for complete comparison chart
    df_sw_combined = pd.concat([
        df_off[df_off["query_id"].isin(["Q2_Single_Col_Sum", "Q4_Filter_Category"])],
        df_sw,
    ], ignore_index=True)
    df_sw_sum = summarize_runs(df_sw_combined, ["table_name", "variant_label", "query_id", "query_type"])
    df_sw_sum.to_csv(RESULTS_DIR / "athena_compression_sweep_summary.csv", index=False)

    # Step D: File size benchmark (small_200 vs medium_16 vs compacted_2, 6 queries x 5 reps = 90 queries)
    fs_q_ids = {"Q1_Full_Count", "Q2_Single_Col_Sum", "Q3_GroupBy_Category", "Q4_Filter_Category", "Q6_Multi_Dim_GroupBy", "Q8_TopN_Sort"}
    tasks_fs = []
    for rep in (1, 2, 3, 4, 5):
        for item in fs_storage_rows:
            tbl = item["table_name"]
            layout = item["layout"]
            for q_id, q_type, sql in build_8_queries(tbl):
                if q_id in fs_q_ids:
                    tasks_fs.append((tbl, layout, q_id, q_type, sql, rep))

    print(f">>> Running {len(tasks_fs)} file-size benchmark queries (3 layouts x 6 queries x 5 reps)...")
    fs_rows = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        for i, res in enumerate(ex.map(run_single, tasks_fs), 1):
            res["layout"] = res["variant_label"]
            fs_rows.append(res)
            if i % 30 == 0 or i == len(tasks_fs):
                print(f"    File-size progress: {i}/{len(tasks_fs)}")

    df_fs = pd.DataFrame(fs_rows)
    df_fs.to_csv(RESULTS_DIR / "athena_small_vs_compacted_raw.csv", index=False)
    df_fs_sum = summarize_runs(df_fs, ["layout", "table_name", "query_id", "query_type"])
    df_fs_sum.to_csv(RESULTS_DIR / "athena_small_vs_compacted_summary.csv", index=False)

    generate_charts(df_off_sum, df_sw_sum, df_fs_sum, df_fs_storage)
    print("All Week 4 official benchmarks and charts saved to", RESULTS_DIR)


if __name__ == "__main__":
    main()
