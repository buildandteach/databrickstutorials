# Databricks notebook source
# MAGIC %md
# MAGIC # Liquid Clustering, predictive optimization and common failures (startup, libraries, out of memory)
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A21 Part 2 · Exam guide (Aug 2026) Section 6, Troubleshooting, Monitoring, and Optimization (10%)**
# MAGIC
# MAGIC Python notebook (with SQL inside `spark.sql`) for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objectives covered:
# MAGIC - Understand the features of Liquid Clustering and predictive optimization.
# MAGIC - Diagnose cluster startup failures, library conflicts, and out-of-memory issues.
# MAGIC
# MAGIC On the job: `gold.daily_sales` (one row per `order_date` and `region`) was partitioned by `order_date` with a nightly `OPTIMIZE ... ZORDER BY (region)` job. The fix: `CLUSTER BY (order_date, region)` (or `CLUSTER BY AUTO`), delete the ZORDER job, and let predictive optimization run `OPTIMIZE`. When a job fails instead of running slowly: sort it into startup, library or out of memory, then driver or executor.
# MAGIC
# MAGIC Memory trick: **Cluster, don't partition; let predictive optimization do the chores.** And: **collect kills the driver, skew kills the executor.**
# MAGIC
# MAGIC **Free Edition status:** expected to work per the docs (not run live): clustered managed tables, `CLUSTER BY AUTO`, `OPTIMIZE` and `OPTIMIZE ... FULL`, `DESCRIBE DETAIL`, the `collect()` versus `groupBy` rewrite, `%pip` and the Environment side pane. **Not confirmed:** whether predictive optimization is enabled on Free Edition (the docs require a Premium plan or above); cell 3 shows you how to check. Init scripts, compute event logs, cluster libraries, pools and driver/worker sizes need classic compute (see `paid_workspace_only.md`).
# MAGIC
# MAGIC Safety: cell 1 creates `workspace.a21_layout` only if it does not exist and creates or replaces one table inside it. Cell 4 drops only that table and then the schema (it fails safely if the schema still holds other objects).
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (Use liquid clustering for tables; Use automatic liquid clustering; Predictive optimization for Unity Catalog managed tables; Query performance insights; Diagnose Lakeflow Jobs performance; Classic compute termination error codes; Troubleshoot compute issues; Install libraries; Notebook-scoped Python libraries; Serverless dependencies; Spark memory issues; Skew and spill; Serverless compute limitations; Free Edition limitations (all fetched Dec 7, 2026). Driver out-of-memory messages: Databricks Knowledge Base, Spark job fails with Driver is temporarily unavailable). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: a clustered practice table
# MAGIC 10,000 fictional rows over 30 days and 5 regions, clustered by `order_date` and `region`. In a CREATE TABLE AS SELECT, `CLUSTER BY` goes after the table name, not in the `SELECT`. Liquid Clustering replaces partitioning and `ZORDER` (it can't be combined with either) and takes up to four keys.

# COMMAND ----------

S = "workspace.a21_layout"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {S}")
spark.sql(f"""
CREATE OR REPLACE TABLE {S}.daily_sales
CLUSTER BY (order_date, region) AS
SELECT date_sub(current_date(), CAST(id % 30 AS INT))
         AS order_date,
       element_at(array('TX','CA','NY','FL','IL'),
         CAST(id % 5 + 1 AS INT)) AS region,
       CAST(id % 90 + 10 AS DECIMAL(18,2)) AS sales
FROM range(10000)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: check the clustering keys
# MAGIC Expected: `clusteringColumns` = `["order_date", "region"]`.

# COMMAND ----------

display(spark.sql(
  f"DESCRIBE DETAIL {S}.daily_sales")
  .select("clusteringColumns"))
# expected: [order_date, region]

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: change the keys, recluster, check predictive optimization
# MAGIC `ALTER TABLE ... CLUSTER BY` changes the keys without rewriting existing data; `OPTIMIZE ... FULL` reclusters what is already there (first time, or after changing keys). `DESCRIBE TABLE EXTENDED` shows a **Predictive Optimization** row: if it is not enabled, `CLUSTER BY AUTO` won't select keys and you run `OPTIMIZE` yourself. Predictive optimization runs `OPTIMIZE` (never `ZORDER`), `VACUUM` and `ANALYZE` on Unity Catalog **managed** tables only, on serverless jobs compute. What it did: the table's History tab or `system.storage.predictive_optimization_operations_history`.

# COMMAND ----------

spark.sql(f"ALTER TABLE {S}.daily_sales "
          "CLUSTER BY (region, order_date)")
spark.sql(f"OPTIMIZE {S}.daily_sales FULL")
display(spark.sql(
  f"DESCRIBE TABLE EXTENDED {S}.daily_sales"))
# read the Predictive Optimization row

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: collect vs groupBy, then clean up
# MAGIC Aggregate in Spark first, so `collect()` returns only 5 rows. `t.collect()` or `t.toPandas()` on a large table pulls every row to the driver (driver out of memory, for example "The spark driver has stopped unexpectedly and is restarting"; more workers don't help).

# COMMAND ----------

from pyspark.sql import functions as F
t = spark.table(f"{S}.daily_sales")
small = (t.groupBy("region")
          .agg(F.sum("sales").alias("sales"))
          .collect())          # 5 rows: safe
print(small)
# Unsafe on a big table: t.collect(), t.toPandas()
spark.sql(f"DROP TABLE IF EXISTS {S}.daily_sales")
spark.sql(f"DROP SCHEMA IF EXISTS {S}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Failure triage (no code: read it in the Jobs UI)
# MAGIC | Run breakdown phase | Likely failure | First check |
# MAGIC |---|---|---|
# MAGIC | Waiting for resources | Startup | Classic: the termination code (`INIT_SCRIPT_FAILURE`, `GLOBAL_INIT_SCRIPT_FAILURE`, `SPARK_STARTUP_FAILURE`, capacity, quota). Serverless: standard performance mode starts in about 4 to 6 minutes; performance-optimized starts faster |
# MAGIC | Library installation | Library conflict | Failed package on the Libraries page (classic), `ImportError`. Check the runtime's preinstalled version, pin versions (`%pip install simplejson==3.19.2`), then `dbutils.library.restartPython()`. Serverless: `%pip` or the Environment side pane, **Reset to defaults** |
# MAGIC | Running | Out of memory | Driver: `collect()`, `toPandas()`, heavy Python, big broadcasts. Executor: skew, too few shuffle partitions (`auto`), big broadcasts, UDFs. Serverless: no memory settings; Python UDF sandbox 1 GiB |
