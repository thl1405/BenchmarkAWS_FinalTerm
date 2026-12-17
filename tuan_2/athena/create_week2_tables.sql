-- DDL mau cho cac bang Tuan 2 trong Glue Data Catalog (benchmark_formats_db)
-- Bo day du 18 bang duoc tao tu dong boi scripts/03_register_validate_athena.py

-- 1. Bang CSV khong nen (khong phan vung)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_csv_none (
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
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION 's3://benchmark-processed-24110275/csv/none/';

-- 2. Bang JSON (SerDe OpenX)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_json_gzip (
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
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
STORED AS TEXTFILE
LOCATION 's3://benchmark-processed-24110275/json/gzip/';

-- 3. Bang Parquet Snappy (khong phan vung)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_parquet_snappy (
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
LOCATION 's3://benchmark-processed-24110275/parquet/snappy/';

-- 4. Bang ORC Snappy (khong phan vung)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_orc_snappy (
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
STORED AS ORC
LOCATION 's3://benchmark-processed-24110275/orc/snappy/';

-- 5. Bang Avro Snappy (khai bao avro.schema.literal)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_avro_snappy (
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
STORED AS AVRO
LOCATION 's3://benchmark-processed-24110275/avro/snappy/'
TBLPROPERTIES ('avro.schema.literal'='{"type":"record","name":"order_record","namespace":"com.benchmark.orders","fields":[{"name":"order_id","type":"long"},{"name":"order_date","type":"string"},{"name":"order_year","type":"int"},{"name":"order_month","type":"int"},{"name":"region","type":"string"},{"name":"category","type":"string"},{"name":"payment_method","type":"string"},{"name":"quantity","type":"int"},{"name":"unit_price","type":"double"},{"name":"discount_rate","type":"double"},{"name":"total_amount","type":"double"},{"name":"customer_tier","type":"string"}]}');

-- 6. Bang Parquet Snappy co phan vung theo (order_year, order_month)
CREATE EXTERNAL TABLE IF NOT EXISTS benchmark_formats_db.orders_w2_part_parquet_snappy (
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
)
PARTITIONED BY (order_year INT, order_month INT)
STORED AS PARQUET
LOCATION 's3://benchmark-processed-24110275/partitioned/parquet_snappy/';

MSCK REPAIR TABLE benchmark_formats_db.orders_w2_part_parquet_snappy;
