"""Week 3: Register 18 5M-row tables, validate counts, measure S3 sizes, and run trial of 8 benchmark queries."""

import json
import subprocess
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

REGION = "us-east-1"
RAW_BUCKET = "benchmark-raw-24110275"
PROCESSED_BUCKET = "benchmark-processed-24110275"
GLUE_DB = "benchmark_formats_db"
ATHENA_WG = "benchmark-wg"

ROOT_DIR = Path(__file__).resolve().parents[2]
RESULTS_DIR = ROOT_DIR / "tuan_3" / "results"
CHARTS_DIR = RESULTS_DIR / "charts"
EVIDENCE_DIR = ROOT_DIR / "tuan_3" / "evidence"

AVRO_SCHEMA_LITERAL = json.dumps({
    "type": "record",
    "name": "order_record",
    "namespace": "com.benchmark.orders",
    "fields": [
        {"name": "order_id", "type": "long"},
        {"name": "order_date", "type": "string"},
        {"name": "order_year", "type": "int"},
        {"name": "order_month", "type": "int"},
        {"name": "region", "type": "string"},
        {"name": "category", "type": "string"},
        {"name": "payment_method", "type": "string"},
        {"name": "quantity", "type": "int"},
        {"name": "unit_price", "type": "double"},
        {"name": "discount_rate", "type": "double"},
        {"name": "total_amount", "type": "double"},
        {"name": "customer_tier", "type": "string"},
    ],
})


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
                "scanned_bytes": stats.get("DataScannedInBytes", 0),
            }
        time.sleep(1.5)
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
    raw_out = run_aws([
        "s3api",
        "list-objects-v2",
        "--bucket",
        bucket,
        "--prefix",
        prefix,
        "--output",
        "json",
    ])
    data = json.loads(raw_out)
    objs = [
        o for o in data.get("Contents", [])
        if o["Size"] > 0 and not o["Key"].endswith("_SUCCESS")
    ]
    return len(objs), sum(o["Size"] for o in objs)


def build_create_table_sql(table_name: str, fmt: str, s3_uri: str, partitioned: bool) -> str:
    if partitioned:
        cols = """
            order_id BIGINT,
            order_date STRING,
            region STRING,
            category STRING,
            payment_method STRING,
            quantity INT,
            unit_price DOUBLE,
            discount_rate DOUBLE,
            total_amount DOUBLE,
            customer_tier STRING
        """
        part_clause = "PARTITIONED BY (order_year INT, order_month INT)"
    else:
        cols = """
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
        """
        part_clause = ""

    if fmt == "csv":
        storage = "ROW FORMAT DELIMITED FIELDS TERMINATED BY ',' STORED AS TEXTFILE"
        props = ""
    elif fmt == "json":
        storage = "ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe' STORED AS TEXTFILE"
        props = ""
    elif fmt == "parquet":
        storage = "STORED AS PARQUET"
        props = ""
    elif fmt == "orc":
        storage = "STORED AS ORC"
        props = ""
    elif fmt == "avro":
        storage = "STORED AS AVRO"
        props = f"TBLPROPERTIES ('avro.schema.literal'='{AVRO_SCHEMA_LITERAL}')"
    else:
        raise ValueError(f"Unsupported format: {fmt}")

    return f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {GLUE_DB}.{table_name} (
        {cols}
    )
    {part_clause}
    {storage}
    LOCATION '{s3_uri}'
    {props};
    """


def build_8_queries(tbl: str) -> list[tuple[str, str, str]]:
    return [
        ("Q1_Full_Count", "Metadata / Full row count", f"SELECT COUNT(*) AS cnt FROM {GLUE_DB}.{tbl};"),
        ("Q2_Single_Col_Sum", "Column Pruning (1 numeric col)", f"SELECT ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl};"),
        ("Q3_GroupBy_Category", "Aggregation by category", f"SELECT category, COUNT(*) AS cnt, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY category;"),
        ("Q4_Filter_Category_Pushdown", "Predicate Pushdown (category='Electronics')", f"SELECT COUNT(*) AS cnt, ROUND(AVG(unit_price), 2) AS avg_p FROM {GLUE_DB}.{tbl} WHERE category = 'Electronics';"),
        ("Q5_Partition_Month_Filter", "Partition Pruning (2025-12)", f"SELECT region, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} WHERE order_year = 2025 AND order_month = 12 GROUP BY region;"),
        ("Q6_Multi_Dim_GroupBy", "Multi-column GroupBy (region, customer_tier)", f"SELECT region, customer_tier, COUNT(*) AS cnt, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY region, customer_tier;"),
        ("Q7_High_Value_Range_Filter", "Range Filter (total_amount > 2500)", f"SELECT COUNT(*) AS cnt, ROUND(MAX(total_amount), 2) AS max_amt FROM {GLUE_DB}.{tbl} WHERE total_amount > 2500.0;"),
        ("Q8_TopN_Sorted_Aggregate", "Top-N Sort (payment_method, category)", f"SELECT payment_method, category, ROUND(SUM(total_amount), 2) AS rev FROM {GLUE_DB}.{tbl} GROUP BY payment_method, category ORDER BY rev DESC LIMIT 10;"),
    ]


def generate_trial_charts(df_trial: pd.DataFrame):
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.edgecolor": "#CBD5E1"})

    # 1. Avg Data Scanned (MiB) across 8 queries by format
    piv_scan = df_trial.pivot(index="query_id", columns="variant_label", values="scanned_mib")
    ax = piv_scan.plot(kind="bar", figsize=(12.5, 5.6), width=0.78)
    ax.set_title("Week 3 Trial Benchmark (5M Rows): Data Scanned (MiB) Across 8 Queries", fontsize=12.5, fontweight="bold")
    ax.set_ylabel("Data Scanned (MiB)")
    ax.set_xlabel("Benchmark Query")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(title="Format Variant", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_w3_trial_data_scanned_8q.png")
    plt.close()

    # 2. Avg Engine Execution Time (ms) across 8 queries by format
    piv_time = df_trial.pivot(index="query_id", columns="variant_label", values="engine_ms")
    ax = piv_time.plot(kind="bar", figsize=(12.5, 5.6), width=0.78)
    ax.set_title("Week 3 Trial Benchmark (5M Rows): Engine Execution Time (ms) Across 8 Queries", fontsize=12.5, fontweight="bold")
    ax.set_ylabel("Engine Execution Time (ms)")
    ax.set_xlabel("Benchmark Query")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(title="Format Variant", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_w3_trial_exec_time_8q.png")
    plt.close()


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    manifest_local = EVIDENCE_DIR / "week3_conversion_manifest.json"
    run_aws([
        "s3",
        "cp",
        f"s3://{PROCESSED_BUCKET}/_metadata/week3_conversion_manifest.json",
        str(manifest_local),
    ])
    manifest = json.loads(manifest_local.read_text(encoding="utf-8"))
    _, raw_bytes = list_s3_prefix_stats(RAW_BUCKET, "dataset_v3/csv/")

    storage_rows = []
    val_rows = []
    for item in manifest["variants"]:
        variant = item["variant"]
        fmt = item["format"]
        comp = item["compression"]
        partitioned = item["partitioned"]
        s3_uri = item["s3_uri"]
        prefix = s3_uri.replace(f"s3://{PROCESSED_BUCKET}/", "")

        obj_count, total_bytes = list_s3_prefix_stats(PROCESSED_BUCKET, prefix)
        ratio = round(raw_bytes / total_bytes, 2) if total_bytes > 0 else 0.0
        saving_pct = round((1.0 - (total_bytes / raw_bytes)) * 100.0, 2) if raw_bytes > 0 else 0.0

        storage_rows.append({
            "variant": variant,
            "format": fmt,
            "compression": comp,
            "partitioned": partitioned,
            "object_count": obj_count,
            "total_bytes": total_bytes,
            "size_mib": round(total_bytes / (1024 * 1024), 2),
            "raw_csv_bytes": raw_bytes,
            "compression_ratio": ratio,
            "space_saving_pct": saving_pct,
            "glue_write_seconds": item["write_seconds"],
            "s3_uri": s3_uri,
        })

        table_name = f"orders_w3_{variant}"
        execute_athena(build_create_table_sql(table_name, fmt, s3_uri, partitioned), f"ddl_{table_name}")
        if partitioned:
            execute_athena(f"MSCK REPAIR TABLE {GLUE_DB}.{table_name};", f"repair_{table_name}")

        cnt_meta = execute_athena(f"SELECT COUNT(*) FROM {GLUE_DB}.{table_name};", f"count_{table_name}")
        obs_rows = fetch_scalar_int(cnt_meta["query_execution_id"])
        val_rows.append({
            "table_name": table_name,
            "observed_rows": obs_rows,
            "matches_5m": obs_rows == manifest["total_rows"],
            "query_execution_id": cnt_meta["query_execution_id"],
            "engine_ms": cnt_meta["engine_ms"],
            "scanned_bytes": cnt_meta["scanned_bytes"],
        })
        print(f"Validated {table_name}: rows={obs_rows:,} | {cnt_meta['engine_ms']} ms | {cnt_meta['scanned_bytes']:,} bytes")

    pd.DataFrame(storage_rows).to_csv(RESULTS_DIR / "s3_storage_5m_benchmark.csv", index=False)
    pd.DataFrame(val_rows).to_csv(RESULTS_DIR / "athena_5m_validation.csv", index=False)

    # Trial run of 8 benchmark queries across 6 representative variants
    trial_targets = [
        ("orders_w3_csv_none", "CSV (None)"),
        ("orders_w3_csv_gzip", "CSV (GZIP)"),
        ("orders_w3_json_gzip", "JSON (GZIP)"),
        ("orders_w3_avro_snappy", "Avro (Snappy)"),
        ("orders_w3_orc_snappy", "ORC (Snappy)"),
        ("orders_w3_parquet_snappy", "Parquet (Snappy)"),
        ("orders_w3_part_parquet_snappy", "Parquet (Snappy + Part)"),
    ]

    trial_rows = []
    for tbl, label in trial_targets:
        for q_id, q_desc, sql in build_8_queries(tbl):
            m = execute_athena(sql, f"{tbl}_{q_id}")
            trial_rows.append({
                "table_name": tbl,
                "variant_label": label,
                "query_id": q_id,
                "query_type": q_desc,
                "query_execution_id": m["query_execution_id"],
                "state": m["state"],
                "engine_ms": m["engine_ms"],
                "total_ms": m["total_ms"],
                "scanned_bytes": m["scanned_bytes"],
                "scanned_mib": round(m["scanned_bytes"] / (1024 * 1024), 4),
            })
            print(f"Trial {label} | {q_id}: {m['engine_ms']} ms | {m['scanned_bytes']:,} bytes")

    df_trial = pd.DataFrame(trial_rows)
    df_trial.to_csv(RESULTS_DIR / "athena_8queries_trial.csv", index=False)
    generate_trial_charts(df_trial)
    print("Saved Week 3 trial benchmark CSVs and charts.")


if __name__ == "__main__":
    main()
