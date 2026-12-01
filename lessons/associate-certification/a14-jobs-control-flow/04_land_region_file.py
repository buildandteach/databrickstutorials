# Databricks notebook source
# MAGIC %md
# MAGIC # 04_land_region_file (Lesson A14 nested task notebook)
# MAGIC The nested task of the `land_region_files` For each task. The job passes one region per iteration as the `region`
# MAGIC parameter (`{{input}}`). It overwrites only that region's folder, so a retry of one iteration gives the same file.
# MAGIC Needs the `gold.exports` volume (lesson notebook cell 8).

# COMMAND ----------

dbutils.widgets.text("region", "TX")

# COMMAND ----------

# 04_land_region_file (A14): one region per iteration
region = dbutils.widgets.get("region")
(spark.sql("""
    SELECT o.order_date, COUNT(*) AS orders,
           SUM(o.amount) AS sales
    FROM silver.orders o JOIN silver.customers c
    USING (customer_id) WHERE c.state = :region
    GROUP BY o.order_date""", args={"region": region})
  .write.mode("overwrite").option("header", True)
  .csv("/Volumes/workspace/gold/exports/daily_sales/"
       f"region={region}"))
