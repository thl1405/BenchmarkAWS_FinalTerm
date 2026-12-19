"""Generate a 5,000,000-row benchmark CSV dataset (~391 MB, inside 300 MB - 1 GB range) and upload to S3 Raw."""

import csv
import random
import subprocess
from datetime import date, timedelta
from pathlib import Path

REGION = "us-east-1"
RAW_BUCKET = "benchmark-raw-24110275"
RAW_S3_KEY = "dataset_v3/csv/orders_5m.csv"

ROOT_DIR = Path(__file__).resolve().parents[2]
LOCAL_CSV = ROOT_DIR / "tuan_3" / "data_local" / "orders_5m.csv"
EVIDENCE_DIR = ROOT_DIR / "tuan_3" / "evidence"


def generate_dataset(csv_path: Path, n_rows: int = 5_000_000) -> int:
    rng = random.Random(24110275)
    regions = ("Ho Chi Minh", "Ha Noi", "Da Nang", "Can Tho", "Hai Phong")
    # Weighted lookup tuple of length 20 for super-fast generation
    region_pool = (
        ("Ho Chi Minh",) * 7
        + ("Ha Noi",) * 6
        + ("Da Nang",) * 3
        + ("Can Tho",) * 2
        + ("Hai Phong",) * 2
    )
    categories = ("Electronics", "Fashion", "Home", "Grocery", "Books", "Sports")
    cat_ranges = {
        "Electronics": (80.0, 950.0),
        "Fashion": (15.0, 140.0),
        "Home": (25.0, 320.0),
        "Grocery": (5.0, 65.0),
        "Books": (6.0, 48.0),
        "Sports": (18.0, 260.0),
    }
    payments = ("EWallet", "Card", "BankTransfer", "COD")
    tier_pool = ("Standard",) * 9 + ("Silver",) * 6 + ("Gold",) * 3 + ("Platinum",) * 2
    discounts = (0.0, 0.05, 0.10, 0.15, 0.20)

    start_date = date(2024, 1, 1)
    date_pool = tuple((start_date + timedelta(days=o)).isoformat() for o in range(730))
    year_pool = tuple((start_date + timedelta(days=o)).year for o in range(730))
    month_pool = tuple((start_date + timedelta(days=o)).month for o in range(730))

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8", buffering=4 * 1024 * 1024) as f:
        writer = csv.writer(f)
        writer.writerow([
            "order_id", "order_date", "order_year", "order_month",
            "region", "category", "payment_method", "quantity",
            "unit_price", "discount_rate", "total_amount", "customer_tier",
        ])
        rr = rng.randrange
        ru = rng.uniform
        for i in range(1, n_rows + 1):
            d_idx = rr(730)
            cat = categories[rr(6)]
            p_min, p_max = cat_ranges[cat]
            qty = rr(1, 7)
            unit_price = round(ru(p_min, p_max), 2)
            disc = discounts[rr(5)]
            total = round(qty * unit_price * (1.0 - disc), 2)
            writer.writerow([
                i,
                date_pool[d_idx],
                year_pool[d_idx],
                month_pool[d_idx],
                region_pool[rr(20)],
                cat,
                payments[rr(4)],
                qty,
                unit_price,
                disc,
                total,
                tier_pool[rr(20)],
            ])
    return csv_path.stat().st_size


def main():
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    size_bytes = generate_dataset(LOCAL_CSV, n_rows=5_000_000)
    print(f"Generated {LOCAL_CSV} ({size_bytes:,} bytes = {size_bytes / (1024*1024):.2f} MiB)")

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
    (EVIDENCE_DIR / "raw_v3_head_object.json").write_text(head.stdout, encoding="utf-8")


if __name__ == "__main__":
    main()
