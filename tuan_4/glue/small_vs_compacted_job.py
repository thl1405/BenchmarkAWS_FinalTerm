"""AWS Glue 4.0 PySpark ETL Job (Week 4): Build small vs medium vs compacted Parquet (Snappy) layouts from 5M-row dataset."""

import json
import sys
import time
import boto3
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from pyspark.sql.types import DoubleType, IntegerType, LongType, StringType, StructField, StructType


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "RAW_S3_PATH", "PROCESSED_BUCKET"])
    sc = SparkContext()
    glue_ctx = GlueContext(sc)
    spark = glue_ctx.spark_session
    job = Job(glue_ctx)
    job.init(args["JOB_NAME"], args)

    raw_path = args["RAW_S3_PATH"]
    processed_bucket = args["PROCESSED_BUCKET"]
    base_out = f"s3://{processed_bucket}/v4/file_size"

    schema = StructType([
        StructField("order_id", LongType(), False),
        StructField("order_date", StringType(), False),
        StructField("order_year", IntegerType(), False),
        StructField("order_month", IntegerType(), False),
        StructField("region", StringType(), False),
        StructField("category", StringType(), False),
        StructField("payment_method", StringType(), False),
        StructField("quantity", IntegerType(), False),
        StructField("unit_price", DoubleType(), False),
        StructField("discount_rate", DoubleType(), False),
        StructField("total_amount", DoubleType(), False),
        StructField("customer_tier", StringType(), False),
    ])

    df = (
        spark.read
        .option("header", "true")
        .schema(schema)
        .csv(raw_path)
        .cache()
    )
    total_rows = df.count()

    layouts = [
        ("small_200", 200, "repartition"),
        ("medium_16", 16, "repartition"),
        ("compacted_2", 2, "coalesce"),
    ]

    results = []
    for name, n_files, method in layouts:
        t0 = time.time()
        out_uri = f"{base_out}/{name}/"
        if method == "repartition":
            df_out = df.repartition(n_files)
        else:
            df_out = df.repartition(4).coalesce(n_files)
        df_out.write.mode("overwrite").option("compression", "snappy").parquet(out_uri)
        elapsed = round(time.time() - t0, 2)
        results.append({
            "layout": name,
            "target_files": n_files,
            "method": method,
            "s3_uri": out_uri,
            "write_seconds": elapsed,
            "row_count": total_rows,
        })

    s3 = boto3.client("s3")
    manifest = {
        "job_name": args["JOB_NAME"],
        "raw_path": raw_path,
        "total_rows": total_rows,
        "layouts": results,
    }
    s3.put_object(
        Bucket=processed_bucket,
        Key="_metadata/week4_file_size_manifest.json",
        Body=json.dumps(manifest, indent=2).encode("utf-8"),
        ContentType="application/json",
    )

    job.commit()


if __name__ == "__main__":
    main()
