-- 03_gold_daily_sales.sql
CREATE OR REPLACE TABLE gold.daily_sales AS
SELECT order_date, COUNT(*) AS orders, SUM(amount) AS sales
FROM silver.orders
GROUP BY order_date;
