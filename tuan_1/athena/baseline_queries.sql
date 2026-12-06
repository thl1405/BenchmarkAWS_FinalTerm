-- Q1: Tong quan tap du lieu baseline
SELECT
    COUNT(*) AS total_orders,
    SUM(quantity) AS total_units,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS avg_order_value
FROM benchmark_formats_db.raw_orders_baseline;

-- Q2: Thong ke theo danh muc san pham
SELECT
    category,
    COUNT(*) AS order_count,
    SUM(quantity) AS total_units,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(AVG(unit_price), 2) AS avg_unit_price
FROM benchmark_formats_db.raw_orders_baseline
GROUP BY category
ORDER BY total_revenue DESC;

-- Q3: Thong ke theo khu vuc
SELECT
    region,
    COUNT(*) AS order_count,
    ROUND(SUM(total_amount), 2) AS total_revenue,
    ROUND(AVG(discount_rate), 4) AS avg_discount
FROM benchmark_formats_db.raw_orders_baseline
GROUP BY region
ORDER BY total_revenue DESC;

-- Q4: Thong ke theo phuong thuc thanh toan va hang khach hang
SELECT
    payment_method,
    customer_tier,
    COUNT(*) AS order_count,
    ROUND(SUM(total_amount), 2) AS total_revenue
FROM benchmark_formats_db.raw_orders_baseline
GROUP BY payment_method, customer_tier
ORDER BY payment_method, total_revenue DESC;

-- Q5: Xu huong don hang theo nam va thang
SELECT
    order_year,
    order_month,
    COUNT(*) AS order_count,
    ROUND(SUM(total_amount), 2) AS total_revenue
FROM benchmark_formats_db.raw_orders_baseline
GROUP BY order_year, order_month
ORDER BY order_year, order_month;
