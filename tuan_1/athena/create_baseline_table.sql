-- Tao bang baseline trong Glue Data Catalog cho du lieu CSV mau Tuan 1
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.raw_orders_baseline (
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
LOCATION 's3://benchmark-raw-24110275/sample_baseline/csv/'
TBLPROPERTIES ('skip.header.line.count'='1');
