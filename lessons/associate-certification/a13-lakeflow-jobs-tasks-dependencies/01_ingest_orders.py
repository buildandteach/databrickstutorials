# Databricks notebook source
# MAGIC %md
# MAGIC # 01_ingest_orders (Lesson A13 task notebook)
# MAGIC The `ingest_orders` task of the `nightly_orders` job. It loads tonight's practice batch of fictional orders into
# MAGIC `bronze.orders`. Run the lesson notebook's cells 1 to 3 first (they create the schemas and night one).
# MAGIC The insert is skipped if the batch is already there, so re-running the job does not duplicate rows.

# COMMAND ----------

spark.sql("USE CATALOG workspace")
spark.sql("""CREATE TABLE IF NOT EXISTS bronze.orders (
  order_id INT, customer_id INT,
  order_date STRING, amount DOUBLE)""")
already = spark.sql(
    "SELECT COUNT(*) FROM bronze.orders WHERE order_date = '2026-11-28'").first()[0]
if already == 0:
    spark.sql("""INSERT INTO bronze.orders VALUES
      (5003, 101, '2026-11-28', 12.00),
      (5004, 104, '2026-11-28', 40.00),
      (5005, 102, '2026-11-28', -5.00)""")
print("bronze.orders rows:", spark.table("bronze.orders").count())
