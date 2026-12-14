"""AWS Glue 4.0 PySpark ETL Job: Convert 2M-row dataset into 5 formats x 3 compressions + partitioned variants."""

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
    base_out = f"s3://{processed_bucket}"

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
        .repartition(4)
        .cache()
    )
    total_rows = df.count()

    # 15 non-partitioned variants (5 formats x 3 compressions)
    non_partitioned_specs = [
        ("csv", "none", {"header": "false", "compression": "none"}),
        ("csv", "gzip", {"header": "false", "compression": "gzip"}),
        ("csv", "bzip2", {"header": "false", "compression": "bzip2"}),
        ("json", "none", {"compression": "none"}),
        ("json", "gzip", {"compression": "gzip"}),
        ("json", "bzip2", {"compression": "bzip2"}),
        ("parquet", "none", {"compression": "uncompressed"}),
        ("parquet", "snappy", {"compression": "snappy"}),
        ("parquet", "gzip", {"compression": "gzip"}),
        ("orc", "none", {"compression": "none"}),
        ("orc", "snappy", {"compression": "snappy"}),
        ("orc", "zlib", {"compression": "zlib"}),
        ("avro", "none", {"compression": "uncompressed"}),
        ("avro", "snappy", {"compression": "snappy"}),
        ("avro", "deflate", {"compression": "deflate"}),
    ]

    results = []
    for fmt, comp, opts in non_partitioned_specs:
        t0 = time.time()
        out_uri = f"{base_out}/{fmt}/{comp}/"
        writer = df.write.mode("overwrite").format(fmt)
        for k, v in opts.items():
            writer = writer.option(k, v)
        writer.save(out_uri)
        elapsed = round(time.time() - t0, 2)
        results.append({
            "variant": f"{fmt}_{comp}",
            "format": fmt,
            "compression": comp,
            "partitioned": False,
            "s3_uri": out_uri,
            "write_seconds": elapsed,
            "row_count": total_rows,
        })

    # 3 partitioned variants (partitioned by order_year, order_month)
    partitioned_specs = [
        ("parquet", "snappy", {"compression": "snappy"}),
        ("orc", "snappy", {"compression": "snappy"}),
        ("csv", "gzip", {"header": "false", "compression": "gzip"}),
    ]
    for fmt, comp, opts in partitioned_specs:
        t0 = time.time()
        out_uri = f"{base_out}/partitioned/{fmt}_{comp}/"
        writer = (
            df.repartition(1, "order_year", "order_month")
            .write
            .mode("overwrite")
            .partitionBy("order_year", "order_month")
            .format(fmt)
        )
        for k, v in opts.items():
            writer = writer.option(k, v)
        writer.save(out_uri)
        elapsed = round(time.time() - t0, 2)
        results.append({
            "variant": f"part_{fmt}_{comp}",
            "format": fmt,
            "compression": comp,
            "partitioned": True,
            "s3_uri": out_uri,
            "write_seconds": elapsed,
            "row_count": total_rows,
        })

    s3 = boto3.client("s3")
    manifest = {
        "job_name": args["JOB_NAME"],
        "raw_path": raw_path,
        "total_rows": total_rows,
        "variants_count": len(results),
        "variants": results,
    }
    s3.put_object(
        Bucket=processed_bucket,
        Key="_metadata/week2_conversion_manifest.json",
        Body=json.dumps(manifest, indent=2).encode("utf-8"),
        ContentType="application/json",
    )

    job.commit()


if __name__ == "__main__":
    main()
