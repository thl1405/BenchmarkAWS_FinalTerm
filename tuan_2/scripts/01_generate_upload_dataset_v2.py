"""Generate a 2,000,000-row benchmark CSV dataset (~155 MB) and upload to S3 Raw."""

import csv
import json
import random
import subprocess
from datetime import date, timedelta
from pathlib import Path

REGION = "us-east-1"
RAW_BUCKET = "benchmark-raw-24110275"
RAW_S3_KEY = "dataset_v2/csv/orders_2m.csv"

ROOT_DIR = Path(__file__).resolve().parents[2]
LOCAL_CSV = ROOT_DIR / "tuan_2" / "data_local" / "orders_2m.csv"
EVIDENCE_DIR = ROOT_DIR / "tuan_2" / "evidence"


def generate_dataset(csv_path: Path, n_rows: int = 2_000_000) -> int:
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

    # Pre-generate 730 date strings (2024-01-01 to 2025-12-30) for fast lookup
    start_date = date(2024, 1, 1)
    date_pool = []
    for offset in range(730):
        d = start_date + timedelta(days=offset)
        date_pool.append((d.isoformat(), d.year, d.month))

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8", buffering=1024 * 1024) as f:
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
        discounts = (0.0, 0.05, 0.10, 0.15, 0.20)
        for i in range(1, n_rows + 1):
            d_str, d_yr, d_mo = date_pool[rng.randrange(730)]
            reg = rng.choices(regions, weights=region_weights, k=1)[0]
            cat = rng.choice(categories)
            pay = rng.choice(payments)
            tier = rng.choices(tiers, weights=tier_weights, k=1)[0]
            qty = rng.randint(1, 6)
            p_min, p_max = cat_price_ranges[cat]
            unit_price = round(rng.uniform(p_min, p_max), 2)
            discount = discounts[rng.randrange(5)]
            total = round(qty * unit_price * (1.0 - discount), 2)
            writer.writerow([
                i, d_str, d_yr, d_mo, reg, cat, pay, qty, unit_price, discount, total, tier
            ])
    return csv_path.stat().st_size


def main():
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    size_bytes = generate_dataset(LOCAL_CSV, n_rows=2_000_000)
    print(f"Generated {LOCAL_CSV} ({size_bytes:,} bytes)")

    proc = subprocess.run(
        ["aws", "--region", REGION, "s3", "cp", str(LOCAL_CSV), f"s3://{RAW_BUCKET}/{RAW_S3_KEY}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"S3 upload failed: {proc.stderr}")
    print(f"Uploaded to s3://{RAW_BUCKET}/{RAW_S3_KEY}")

    head = subprocess.run(
        ["aws", "--region", REGION, "s3api", "head-object", "--bucket", RAW_BUCKET, "--key", RAW_S3_KEY, "--output", "json"],
        capture_output=True,
        text=True,
        check=True,
    )
    (EVIDENCE_DIR / "raw_v2_head_object.json").write_text(head.stdout, encoding="utf-8")


if __name__ == "__main__":
    main()
