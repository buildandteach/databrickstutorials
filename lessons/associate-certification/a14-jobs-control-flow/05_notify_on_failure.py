# Databricks notebook source
# MAGIC %md
# MAGIC # 05_notify_on_failure (Lesson A14 fail-path task notebook)
# MAGIC Runs only when at least one of `ingest_orders`, `silver_orders`, `gold_daily_sales` or `land_region_files` failed
# MAGIC (Run if: At least one failed). On a good night it is marked Excluded and skipped. Replace the print with your own alert,
# MAGIC or use the job's email notifications.

# COMMAND ----------

print("nightly_orders: at least one task failed after its retries. Check the job run page.")
