"""Register 18 Week 2 Glue tables, validate row counts in Athena, measure S3 sizes, and plot Week 2 charts."""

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
RESULTS_DIR = ROOT_DIR / "tuan_2" / "results"
CHARTS_DIR = RESULTS_DIR / "charts"
EVIDENCE_DIR = ROOT_DIR / "tuan_2" / "evidence"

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

    for _ in range(90):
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
                "output_location": detail["ResultConfiguration"]["OutputLocation"],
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
    total_bytes = sum(o["Size"] for o in objs)
    return len(objs), total_bytes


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


def generate_charts(df_storage: pd.DataFrame, df_val: pd.DataFrame):
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.edgecolor": "#CBD5E1"})

    # 1. S3 Storage Size (MB) across 15 non-partitioned variants
    df_np = df_storage[~df_storage["partitioned"]].copy()
    df_np["size_mib"] = df_np["total_bytes"] / (1024 * 1024)
    df_np_sorted = df_np.sort_values("size_mib", ascending=True)

    fig, ax = plt.subplots(figsize=(10.5, 6.4))
    colors = {
        "parquet": "#2563EB",
        "orc": "#0D9488",
        "avro": "#7C3AED",
        "csv": "#EA580C",
        "json": "#DC2626",
    }
    bar_colors = [colors.get(f, "#64748B") for f in df_np_sorted["format"]]
    bars = ax.barh(df_np_sorted["variant"], df_np_sorted["size_mib"], color=bar_colors)
    ax.set_title("S3 Storage Size by Format & Compression (2,000,000 Rows)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Storage Size (MiB)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b in bars:
        w = b.get_width()
        ax.text(w + 4, b.get_y() + b.get_height() / 2, f"{w:.2f} MiB", va="center", fontsize=8.5)
    ax.set_xlim(0, df_np_sorted["size_mib"].max() * 1.18)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_s3_storage_size_by_format.png")
    plt.close(fig)

    # 2. Compression Ratio vs Raw CSV
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    df_ratio = df_np.sort_values("space_saving_pct", ascending=False)
    bars = ax.bar(df_ratio["variant"], df_ratio["space_saving_pct"], color="#0284C7")
    ax.set_title("Storage Space Reduction vs Uncompressed Raw CSV (%)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Space Saved (%)")
    ax.tick_params(axis="x", rotation=38)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.2 if h >= 0 else h - 4.0, f"{h:.1f}%", ha="center", fontsize=8)
    ax.axhline(0, color="#334155", linewidth=0.9)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_space_saving_vs_raw_csv.png")
    plt.close(fig)

    # 3. Athena COUNT(*) Data Scanned (MiB) across variants
    df_v = df_val.copy()
    df_v["scanned_mib"] = df_v["scanned_bytes"] / (1024 * 1024)
    df_v_sorted = df_v.sort_values("scanned_mib", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 6.8))
    bars = ax.barh(df_v_sorted["table_name"], df_v_sorted["scanned_mib"], color="#0D9488")
    ax.set_title("Athena Validation SELECT COUNT(*) - Data Scanned (MiB)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("Data Scanned (MiB)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b in bars:
        w = b.get_width()
        ax.text(w + 4, b.get_y() + b.get_height() / 2, f"{w:.2f} MiB", va="center", fontsize=8.2)
    ax.set_xlim(0, df_v_sorted["scanned_mib"].max() * 1.18)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_athena_count_scan_bytes.png")
    plt.close(fig)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Download Glue conversion manifest
    manifest_local = EVIDENCE_DIR / "week2_conversion_manifest.json"
    run_aws([
        "s3",
        "cp",
        f"s3://{PROCESSED_BUCKET}/_metadata/week2_conversion_manifest.json",
        str(manifest_local),
    ])
    manifest = json.loads(manifest_local.read_text(encoding="utf-8"))

    # Get Raw v2 size for baseline comparison
    _, raw_bytes = list_s3_prefix_stats(RAW_BUCKET, "dataset_v2/csv/")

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

        table_name = f"orders_w2_{variant}"
        ddl = build_create_table_sql(table_name, fmt, s3_uri, partitioned)
        execute_athena(ddl, f"ddl_{table_name}")

        if partitioned:
            execute_athena(f"MSCK REPAIR TABLE {GLUE_DB}.{table_name};", f"repair_{table_name}")

        cnt_meta = execute_athena(
            f"SELECT COUNT(*) AS row_count FROM {GLUE_DB}.{table_name};",
            f"count_{table_name}",
        )
        observed_rows = fetch_scalar_int(cnt_meta["query_execution_id"])
        val_rows.append({
            "table_name": table_name,
            "format": fmt,
            "compression": comp,
            "partitioned": partitioned,
            "observed_rows": observed_rows,
            "matches_2m": observed_rows == manifest["total_rows"],
            "query_execution_id": cnt_meta["query_execution_id"],
            "state": cnt_meta["state"],
            "engine_ms": cnt_meta["engine_ms"],
            "total_ms": cnt_meta["total_ms"],
            "scanned_bytes": cnt_meta["scanned_bytes"],
        })
        print(f"Validated {table_name}: rows={observed_rows:,} | {cnt_meta['engine_ms']} ms | {cnt_meta['scanned_bytes']:,} bytes")

    df_storage = pd.DataFrame(storage_rows)
    df_val = pd.DataFrame(val_rows)
    df_storage.to_csv(RESULTS_DIR / "s3_storage_benchmark.csv", index=False)
    df_val.to_csv(RESULTS_DIR / "athena_week2_validation.csv", index=False)

    generate_charts(df_storage, df_val)
    print("Saved Week 2 CSVs and charts to", RESULTS_DIR)


if __name__ == "__main__":
    main()
