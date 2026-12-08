# Databricks notebook source
# MAGIC %md
# MAGIC # Monitoring Lakeflow Jobs and reading the Spark UI: skew, shuffle and spill
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A21 Part 1 · Exam guide (Aug 2026) Section 6, Troubleshooting, Monitoring, and Optimization (10%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objectives covered:
# MAGIC - Identify trends in job performance using the Lakeflow Jobs run history view to compare current execution times against historical baselines.
# MAGIC - Use the Lakeflow Jobs UI to monitor pipeline health by interpreting job statuses, viewing directed acyclic graph (DAG) task graphs to spot upstream blockers, and tracking pipeline run times and failure rates.
# MAGIC - Identify common performance bottlenecks such as data skew, shuffling, and disk spilling by interpreting stage-level metrics in the Spark UI.
# MAGIC
# MAGIC On the job: the nightly `orders_nightly` job (A13 to A15) usually takes about 12 minutes. Last night it took about 25, and only `gold_daily_sales` grew. The longest stage has one task far slower than the 75th percentile that reads most of the shuffle data: skew on one hot `customer_id`.
# MAGIC
# MAGIC Memory trick: **When, where, why.** Run history tells you *when* it got slow, the task graph tells you *where*, and the stage metrics tell you *why*.
# MAGIC
# MAGIC **Free Edition status:** Free Edition is serverless only, and the Spark UI is **not available on serverless compute**. This notebook builds a skewed table you can inspect with the job run views, performance insights and the query profile. The Spark UI stage pages and Summary Metrics need classic compute (see `paid_workspace_only.md`). Not confirmed: which performance insights appear for this query on Free Edition.
# MAGIC
# MAGIC Safety: cell 1 creates `workspace.a21_monitor` only if it does not exist and writes three tables inside it with `mode("overwrite")`. Cell 4 drops only those three tables and then the schema (it fails safely if the schema still holds other objects).
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (Monitoring and observability for Lakeflow Jobs; Diagnose Lakeflow Jobs performance; Add notifications on a job; Diagnose cost and performance issues using the Spark UI (jobs timeline, diagnosing a long job, skew and spill); Query profile; Query performance insights; Serverless compute limitations; Free Edition limitations (all fetched Dec 7, 2026)). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Before the notebook: read the job's history (Lakeflow Jobs UI)
# MAGIC 1. **Jobs & Pipelines** > your job > **Runs** tab. In the **matrix view**, each column is a run; the **Run total duration** bar height is the run time, and each task cell shows duration and status on hover. History is kept for 60 days.
# MAGIC 2. Set an **expected duration** on the job and add a **Duration Warning** notification, so slow runs show a warning and send an email.
# MAGIC 3. Run status comes from the **leaf tasks** (tasks with no downstream dependencies): Succeeded, **Succeeded with failures** (a task failed but every leaf task succeeded), Failed (a leaf task failed), Skipped, Timed Out, Canceled.
# MAGIC 4. Open a run: **Graph** (the DAG, upstream blockers), **Timeline**, **List**. Hover over **Duration** for Queued, Waiting for resources, Library installation and Running.
# MAGIC 5. Failure rates: **Jobs & Pipelines** > **Runs** tab (all jobs, 60 days) > Finished runs count (48 hours) and Top 5 error types. Non-admins filter **Run as** to themselves.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: practice schema and skewed fictional orders
# MAGIC 200,000 fictional orders over 7 days. 80% of them belong to `customer_id` 1001 (a wholesale bulk import), so a join or group-by on `customer_id` puts most rows in one shuffle partition.

# COMMAND ----------

from pyspark.sql import functions as F
S = "workspace.a21_monitor"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {S}")
orders = (spark.range(200000)
  .withColumn("customer_id", F.when(
      F.col("id") % 10 < 8, 1001)
      .otherwise(F.col("id") % 500 + 1))
  .withColumn("order_date", F.date_sub(
      F.current_date(), (F.col("id") % 7).cast("int")))
  .withColumn("amount", (F.col("id") % 90 + 10) * 1.0))
orders.write.mode("overwrite").saveAsTable(f"{S}.orders")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: customers and the hot key check
# MAGIC A small customers table (1,001 rows, a `state` per customer), then the row count per key. Expected: `customer_id` 1001 first with 160,000 rows; then 100 other customers with 400 rows each (the remaining 40,000 rows).

# COMMAND ----------

states = ["TX", "CA", "NY", "FL", "IL"]
(spark.range(1, 1002)
  .withColumnRenamed("id", "customer_id")
  .withColumn("state", F.element_at(F.array(
      *[F.lit(s) for s in states]),
      (F.col("customer_id") % 5 + 1).cast("int")))
  .write.mode("overwrite")
  .saveAsTable(f"{S}.customers"))
(spark.table(f"{S}.orders").groupBy("customer_id")
  .count().orderBy(F.desc("count")).show(5))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: the gold aggregation, then the query profile
# MAGIC Same logic as `03_gold_daily_sales.sql` with the new `region` column. After it runs, open the query profile from the link under the cell (**See performance**). Look at **Top operators**, the **Shuffle** operator, and any performance insights (lightbulb), such as `DATA_SKEW` or `DATA_SPILL`. On this small fictional table, an insight may not appear (unconfirmed); on a real hot key it would.

# COMMAND ----------

o = spark.table(f"{S}.orders")
c = spark.table(f"{S}.customers")
gold = (o.join(c, "customer_id")
  .groupBy("order_date", F.col("state").alias("region"))
  .agg(F.count("*").alias("orders"),
       F.sum("amount").alias("sales")))
gold.write.mode("overwrite") \
    .saveAsTable(f"{S}.daily_sales")
# Then: See performance under this cell
#   > query profile > Top operators

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: broadcast the small side, then clean up
# MAGIC `customers` is small, so a broadcast join sends it to every executor and the orders are not shuffled for the join (Lesson A12). Expected plan: `BroadcastHashJoin`. Other skew fixes from the docs: adaptive query execution (AQE, on by default) splits skewed partitions in sort merge and shuffle hash joins when a partition is larger than 5 times the median and 256 MB; salt or pre-aggregate a hot key; Liquid Clustering for layout skew (Part 2). For spill without skew: `spark.sql.shuffle.partitions` = `auto`, fewer rows or columns, or workers with more memory. Then re-measure against the baseline.

# COMMAND ----------

gold_b = (o.join(F.broadcast(c), "customer_id")
  .groupBy("order_date", F.col("state").alias("region"))
  .agg(F.count("*").alias("orders"),
       F.sum("amount").alias("sales")))
gold_b.explain()   # expect BroadcastHashJoin
for t in ["daily_sales", "customers", "orders"]:
    spark.sql(f"DROP TABLE IF EXISTS {S}.{t}")
spark.sql(f"DROP SCHEMA IF EXISTS {S}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Checklist
# MAGIC 1. Baseline: is this run slower than recent runs? 2. Which task grew, and in which phase? 3. Serverless: compare rows read and written with a fast run. 4. Spark UI (classic): jobs timeline > longest job > longest stage. 5. Skew: Max duration 50% or more above the 75th percentile, one task reading most of the shuffle data. Spill: Spill (Memory) and Spill (Disk) on the stage. 6. Fix one thing and re-measure.
