-- 02_silver_orders.sql
CREATE OR REPLACE TABLE silver.orders AS
SELECT order_id, customer_id,
       CAST(order_date AS DATE) AS order_date,
       CAST(amount AS DECIMAL(10,2)) AS amount
FROM bronze.orders
WHERE order_id IS NOT NULL AND amount >= 0;
