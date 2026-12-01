# Databricks notebook source
# MAGIC %md
# MAGIC # 01_ingest_orders (Lesson A15 task notebook)
# MAGIC The `ingest_orders` task of the `orders_ingest` job, which a **file arrival trigger** on
# MAGIC `/Volumes/workspace/bronze/landing/orders/` starts. A `MERGE` on `order_id` (Lesson A14) inserts only orders that are not in
# MAGIC `bronze.orders` yet, so a run that a re-sent or extra file starts adds nothing twice. Run the lesson notebook's cells 1 to 3 first.

# COMMAND ----------

# 01_ingest_orders (A15): started by new files, safe to rerun
merge_sql = """
  MERGE INTO bronze.orders AS t
  USING (SELECT * FROM read_files(
    '/Volumes/workspace/bronze/landing/orders/',
    format => 'csv', header => true,
    schema => 'order_id INT, customer_id INT,
               order_date STRING, amount DOUBLE')) AS s
  ON t.order_id = s.order_id
  WHEN NOT MATCHED THEN INSERT *"""
before = spark.table("bronze.orders").count()
spark.sql(merge_sql)
print("new rows:", spark.table("bronze.orders").count() - before)
