"""Generate a 50,000-row baseline CSV dataset, upload to S3, run 5 Athena queries, and build Week 1 charts."""

import csv
import json
import random
import subprocess
import time
from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

REGION = "us-east-1"
RAW_BUCKET = "benchmark-raw-24110275"
RESULTS_BUCKET = "benchmark-athena-results-24110275"
GLUE_DB = "benchmark_formats_db"
ATHENA_WG = "benchmark-wg"
RAW_S3_KEY = "sample_baseline/csv/orders_baseline_50k.csv"

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_LOCAL_DIR = ROOT_DIR / "tuan_1" / "data_local"
RESULTS_DIR = ROOT_DIR / "tuan_1" / "results" / "athena_baseline"
CHARTS_DIR = ROOT_DIR / "tuan_1" / "results" / "charts"
EVIDENCE_DIR = ROOT_DIR / "tuan_1" / "evidence"


def run_aws(args):
    proc = subprocess.run(
        ["aws", "--region", REGION] + args,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"AWS CLI failed ({' '.join(args)}): {proc.stderr.strip()}")
    return proc.stdout.strip()


def generate_dataset(csv_path: Path, n_rows: int = 50000):
    rng = random.Random(24110275)
    regions = ["Ho Chi Minh", "Ha Noi", "Da Nang", "Can Tho", "Hai Phong"]
    region_weights = [0.36, 0.28, 0.16, 0.11, 0.09]
    categories = ["Electronics", "Fashion", "Home", "Grocery", "Books", "Sports"]
    cat_price_ranges = {
        "Electronics": (80.0, 950.0),
        "Fashion": (15.0, 140.0),
        "Home": (25.0, 320.0),
        "Grocery": (5.0, 65.0),
        "Books": (6.0, 48.0),
        "Sports": (18.0, 260.0),
    }
    payments = ["EWallet", "Card", "BankTransfer", "COD"]
    tiers = ["Standard", "Silver", "Gold", "Platinum"]
    tier_weights = [0.45, 0.30, 0.18, 0.07]

    start_date = date(2025, 1, 1)
    days_span = 365

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "order_id",
            "order_date",
            "order_year",
            "order_month",
            "region",
            "category",
            "payment_method",
            "quantity",
            "unit_price",
            "discount_rate",
            "total_amount",
            "customer_tier",
        ])
        for i in range(1, n_rows + 1):
            d = start_date + timedelta(days=rng.randrange(days_span))
            reg = rng.choices(regions, weights=region_weights, k=1)[0]
            cat = rng.choice(categories)
            pay = rng.choice(payments)
            tier = rng.choices(tiers, weights=tier_weights, k=1)[0]
            qty = rng.randint(1, 6)
            p_min, p_max = cat_price_ranges[cat]
            unit_price = round(rng.uniform(p_min, p_max), 2)
            discount = round(rng.choice([0.0, 0.05, 0.10, 0.15, 0.20]), 2)
            total = round(qty * unit_price * (1.0 - discount), 2)
            writer.writerow([
                i,
                d.isoformat(),
                d.year,
                d.month,
                reg,
                cat,
                pay,
                qty,
                unit_price,
                discount,
                total,
                tier,
            ])
    return csv_path.stat().st_size


def execute_athena_query(sql: str, label: str):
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

    for _ in range(60):
        detail_raw = run_aws([
            "athena",
            "get-query-execution",
            "--query-execution-id",
            qid,
            "--output",
            "json",
        ])
        detail = json.loads(detail_raw)["QueryExecution"]
        state = detail["Status"]["State"]
        if state in ("SUCCEEDED", "FAILED", "CANCELLED"):
            if state != "SUCCEEDED":
                reason = detail["Status"].get("StateChangeReason", "Unknown")
                raise RuntimeError(f"Athena query {label} ({qid}) {state}: {reason}")
            stats = detail.get("Statistics", {})
            return {
                "query_name": label,
                "query_execution_id": qid,
                "state": state,
                "engine_execution_time_ms": stats.get("EngineExecutionTimeInMillis", 0),
                "total_execution_time_ms": stats.get("TotalExecutionTimeInMillis", 0),
                "data_scanned_bytes": stats.get("DataScannedInBytes", 0),
                "output_location": detail["ResultConfiguration"]["OutputLocation"],
            }
        time.sleep(1.5)
    raise TimeoutError(f"Timed out waiting for Athena query {label} ({qid})")


def generate_charts(results_dir: Path, charts_dir: Path):
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.edgecolor": "#CBD5E1"})

    # 1. Revenue by Category
    df_cat = pd.read_csv(results_dir / "q2_by_category.csv").sort_values("total_revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.barh(df_cat["category"], df_cat["total_revenue"] / 1e6, color="#2563EB")
    ax.set_title("Baseline Revenue by Category (50,000 Orders)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Total Revenue (Million USD)")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    for b in bars:
        w = b.get_width()
        ax.text(w + 0.08, b.get_y() + b.get_height() / 2, f"{w:.2f}M", va="center", fontsize=9)
    ax.set_xlim(0, df_cat["total_revenue"].max() / 1e6 * 1.18)
    plt.tight_layout()
    plt.savefig(charts_dir / "01_revenue_by_category.png")
    plt.close(fig)

    # 2. Orders by Region
    df_reg = pd.read_csv(results_dir / "q3_by_region.csv").sort_values("order_count", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(df_reg["region"], df_reg["order_count"], color="#0D9488")
    ax.set_title("Order Distribution by Region (Baseline Sample)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Number of Orders")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 250, f"{int(h):,}", ha="center", fontsize=9)
    ax.set_ylim(0, df_reg["order_count"].max() * 1.15)
    plt.tight_layout()
    plt.savefig(charts_dir / "02_orders_by_region.png")
    plt.close(fig)

    # 3. Monthly Trend
    df_mon = pd.read_csv(results_dir / "q5_monthly_trend.csv").sort_values(["order_year", "order_month"])
    labels = [f"{int(r.order_year)}-{int(r.order_month):02d}" for _, r in df_mon.iterrows()]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(labels, df_mon["total_revenue"] / 1e6, marker="o", linewidth=2.2, color="#7C3AED")
    ax.set_title("Monthly Revenue Trend (Baseline Dataset)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Total Revenue (Million USD)")
    ax.set_xlabel("Month")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(charts_dir / "03_monthly_revenue_trend.png")
    plt.close(fig)

    # 4. Athena Baseline Query Metrics
    df_m = pd.read_csv(results_dir / "query_metrics.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))
    ax1.bar(df_m["query_name"], df_m["engine_execution_time_ms"], color="#EA580C")
    ax1.set_title("Athena Engine Execution Time (ms)", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Milliseconds")
    ax1.tick_params(axis="x", rotation=22)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for i, v in enumerate(df_m["engine_execution_time_ms"]):
        ax1.text(i, v + max(df_m["engine_execution_time_ms"]) * 0.02, f"{v} ms", ha="center", fontsize=8.5)

    ax2.bar(df_m["query_name"], df_m["data_scanned_bytes"] / (1024 * 1024), color="#0284C7")
    ax2.set_title("Athena Data Scanned (MB) - CSV Uncompressed", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Megabytes Scanned")
    ax2.tick_params(axis="x", rotation=22)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for i, v in enumerate(df_m["data_scanned_bytes"] / (1024 * 1024)):
        ax2.text(i, v + max(df_m["data_scanned_bytes"] / (1024 * 1024)) * 0.02, f"{v:.2f} MB", ha="center", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(charts_dir / "04_athena_baseline_metrics.png")
    plt.close(fig)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate and upload dataset
    local_csv = DATA_LOCAL_DIR / "orders_baseline_50k.csv"
    file_bytes = generate_dataset(local_csv, n_rows=50000)
    print(f"Generated {local_csv} ({file_bytes:,} bytes)")

    run_aws(["s3", "cp", str(local_csv), f"s3://{RAW_BUCKET}/{RAW_S3_KEY}"])
    print(f"Uploaded to s3://{RAW_BUCKET}/{RAW_S3_KEY}")

    # 2. Register Glue External Table via Athena DDL
    ddl_sql = f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {GLUE_DB}.raw_orders_baseline (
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
    ROW FORMAT DELIMITED
    FIELDS TERMINATED BY ','
    STORED AS TEXTFILE
    LOCATION 's3://{RAW_BUCKET}/sample_baseline/csv/'
    TBLPROPERTIES ('skip.header.line.count'='1');
    """
    ddl_meta = execute_athena_query(ddl_sql, "ddl_create_raw_orders_baseline")
    print(f"DDL succeeded: {ddl_meta['query_execution_id']}")

    # 3. Execute 5 baseline queries
    queries = [
        (
            "q1_summary",
            f"""
            SELECT COUNT(*) AS total_orders,
                   SUM(quantity) AS total_units,
                   ROUND(SUM(total_amount), 2) AS total_revenue,
                   ROUND(AVG(total_amount), 2) AS avg_order_value
            FROM {GLUE_DB}.raw_orders_baseline;
            """,
        ),
        (
            "q2_by_category",
            f"""
            SELECT category,
                   COUNT(*) AS order_count,
                   SUM(quantity) AS total_units,
                   ROUND(SUM(total_amount), 2) AS total_revenue,
                   ROUND(AVG(unit_price), 2) AS avg_unit_price
            FROM {GLUE_DB}.raw_orders_baseline
            GROUP BY category
            ORDER BY total_revenue DESC;
            """,
        ),
        (
            "q3_by_region",
            f"""
            SELECT region,
                   COUNT(*) AS order_count,
                   ROUND(SUM(total_amount), 2) AS total_revenue,
                   ROUND(AVG(discount_rate), 4) AS avg_discount
            FROM {GLUE_DB}.raw_orders_baseline
            GROUP BY region
            ORDER BY total_revenue DESC;
            """,
        ),
        (
            "q4_by_payment_tier",
            f"""
            SELECT payment_method,
                   customer_tier,
                   COUNT(*) AS order_count,
                   ROUND(SUM(total_amount), 2) AS total_revenue
            FROM {GLUE_DB}.raw_orders_baseline
            GROUP BY payment_method, customer_tier
            ORDER BY payment_method, total_revenue DESC;
            """,
        ),
        (
            "q5_monthly_trend",
            f"""
            SELECT order_year,
                   order_month,
                   COUNT(*) AS order_count,
                   ROUND(SUM(total_amount), 2) AS total_revenue
            FROM {GLUE_DB}.raw_orders_baseline
            GROUP BY order_year, order_month
            ORDER BY order_year, order_month;
            """,
        ),
    ]

    metrics = []
    for name, sql in queries:
        m = execute_athena_query(sql, name)
        out_csv = RESULTS_DIR / f"{name}.csv"
        run_aws(["s3", "cp", m["output_location"], str(out_csv)])
        metrics.append(m)
        print(f"{name}: {m['state']} | {m['engine_execution_time_ms']} ms | {m['data_scanned_bytes']:,} bytes")

    metrics_df = pd.DataFrame(metrics)
    metrics_df.to_csv(RESULTS_DIR / "query_metrics.csv", index=False)

    # Save JSON evidence for queries and Glue table
    table_info = json.loads(run_aws(["glue", "get-table", "--database-name", GLUE_DB, "--name", "raw_orders_baseline", "--output", "json"]))
    s3_head = json.loads(run_aws(["s3api", "head-object", "--bucket", RAW_BUCKET, "--key", RAW_S3_KEY, "--output", "json"]))
    evidence_payload = {
        "raw_csv_bytes": file_bytes,
        "s3_uri": f"s3://{RAW_BUCKET}/{RAW_S3_KEY}",
        "s3_etag": s3_head.get("ETag"),
        "glue_table_name": table_info["Table"]["Name"],
        "glue_table_columns": len(table_info["Table"]["StorageDescriptor"]["Columns"]),
        "ddl_execution": ddl_meta,
        "baseline_queries": metrics,
    }
    (EVIDENCE_DIR / "athena_baseline_executions.json").write_text(
        json.dumps(evidence_payload, indent=2, default=str),
        encoding="utf-8",
    )

    # 4. Generate charts
    generate_charts(RESULTS_DIR, CHARTS_DIR)
    print("Generated 4 PNG charts in", CHARTS_DIR)


if __name__ == "__main__":
    main()
