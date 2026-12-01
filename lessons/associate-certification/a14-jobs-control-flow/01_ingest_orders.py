# Databricks notebook source
# MAGIC %md
# MAGIC # 01_ingest_orders (Lesson A14 task notebook)
# MAGIC The `ingest_orders` task of the `nightly_orders` job (retries: 2). A `MERGE` on `order_id` inserts only orders that are
# MAGIC not in `bronze.orders` yet, so a retry adds nothing (safe to rerun, safe to retry). Saves the number of new rows as the
# MAGIC task value `new_rows` for the `has_new_orders` If/else condition task. Run the lesson notebook's cells 1 to 3 first.

# COMMAND ----------

# 01_ingest_orders (A14): safe to retry
before = spark.table("bronze.orders").count()
spark.sql("""
  MERGE INTO bronze.orders AS t
  USING (SELECT * FROM read_files(
    '/Volumes/workspace/bronze/landing/orders/',
    format => 'csv', header => true,
    schema => 'order_id INT, customer_id INT,
               order_date STRING, amount DOUBLE')) AS s
  ON t.order_id = s.order_id
  WHEN NOT MATCHED THEN INSERT *""")
new_rows = spark.table("bronze.orders").count() - before
dbutils.jobs.taskValues.set(key="new_rows",
                            value=new_rows)

# a second run adds nothing: new_rows = 0
# COPY INTO (A03) and Auto Loader (A04)
# are also safe to re-run: they skip
# files they already loaded
