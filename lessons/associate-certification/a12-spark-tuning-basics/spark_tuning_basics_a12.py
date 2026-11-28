# Databricks notebook source
# MAGIC %md
# MAGIC # Spark Tuning Basics: Shuffle Partitions, Memory, Broadcast Threshold, Re-measure
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A12 · Exam guide (Aug 2026) Section 3, Data Transformation and Modeling (22%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Cell 10 is a SQL cell. Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered: understand the basic tuning parameters (`spark.sql.shuffle.partitions`, `spark.default.parallelism`, `spark.executor.memory` and `spark.driver.memory`, `spark.sql.autoBroadcastJoinThreshold`) and re-measure the performance.
# MAGIC
# MAGIC On the job: the daily report joins 5,000,000 orders (`silver.orders_big`) to 100,000 customers (`silver.customers_big`) and totals orders and sales by state (TX, CO, OK, NM). After a shared config change set the broadcast threshold to `-1`, the plan shows a `SortMergeJoin` and the report got slower.
# MAGIC
# MAGIC Free Edition is partial for this lesson. Serverless notebooks allow only a few Spark properties: `spark.sql.shuffle.partitions` is one of them. `spark.sql.autoBroadcastJoinThreshold`, `spark.default.parallelism` and executor or driver memory are **classic compute only (paid)**, so cell 7 is commented out. The broadcast hint (cells 9 and 10) works on serverless. Serverless has no Spark UI; use the query profile.
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `silver` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran Lesson A11, run its cleanup cell first). It creates that NEW schema and everything else lives inside it. Run the cleanup cell at the end when you are done.
# MAGIC
# MAGIC Observed vs expected: the timings and plans quoted here were observed in a local Apache Spark 4.0.1 run (local mode, 4 cores, open-source Delta Lake 4.0.0), not on Databricks. Your numbers will differ: measure your own. Databricks behavior (serverless settable properties, Adaptive Query Execution (AQE) defaults) is expected, from the Databricks docs. Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## The four settings
# MAGIC | Setting | What it controls | Default (Apache Spark) | Serverless / Free Edition |
# MAGIC |---|---|---|---|
# MAGIC | `spark.sql.shuffle.partitions` | Partitions after a shuffle for DataFrame and SQL joins and aggregations | `200` (Databricks serverless: `auto`) | Can be set |
# MAGIC | `spark.default.parallelism` | Default partitions for RDD operations (`parallelize`, `reduceByKey`, RDD `join`) | Total executor cores (at least 2) | Not settable (no RDD APIs on serverless) |
# MAGIC | `spark.executor.memory`, `spark.driver.memory` | Memory per executor and for the driver, set when the compute starts | `1g` each | Not settable (Databricks sizes serverless) |
# MAGIC | `spark.sql.autoBroadcastJoinThreshold` | Largest table, in bytes, broadcast to every worker in a join; `-1` turns it off | `10485760` (10 MB) | Not settable (use a broadcast hint) |
# MAGIC
# MAGIC On Databricks, AQE can also switch a sort merge join to a broadcast join at runtime (`spark.databricks.adaptive.autoBroadcastJoinThreshold`, 30 MB default).

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: a new silver schema
# MAGIC Stops if `workspace.silver` already exists.

# COMMAND ----------

from pyspark.sql import functions as F

names = [r[0] for r in spark.sql(
    "SHOW SCHEMAS IN workspace").collect()]
assert "silver" not in names, "silver exists"

spark.sql("USE CATALOG workspace")
spark.sql("CREATE SCHEMA silver")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: silver.customers_big
# MAGIC 100,000 customers, 25,000 in each of TX, CO, OK and NM.

# COMMAND ----------

states = F.array(*[F.lit(s) for s in
                   ["TX", "CO", "OK", "NM"]])
(spark.range(100000)
  .select((F.col("id") + 100001).cast("int")
            .alias("customer_id"),
          F.concat(F.lit("Customer "), F.col("id"))
            .alias("customer_name"),
          F.element_at(states, (F.col("id") % 4 + 1)
            .cast("int")).alias("state"))
  .write.saveAsTable("silver.customers_big"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: silver.orders_big
# MAGIC 5,000,000 practice orders, Nov 1 to Nov 28, 2026.

# COMMAND ----------

(spark.range(5000000)
  .select((F.col("id") + 6000001).alias("order_id"),
          (F.col("id") % 100000 + 100001).cast("int")
            .alias("customer_id"),
          F.date_add(F.lit("2026-11-01").cast("date"),
                     (F.col("id") % 28).cast("int"))
            .alias("order_date"),
          ((F.col("id") % 5000) / 100 + 5)
            .cast("decimal(10,2)").alias("amount"))
  .write.saveAsTable("silver.orders_big"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: the daily report as a function
# MAGIC A function, so every run builds the exact same query.

# COMMAND ----------

def orders_by_state():
    o = spark.table("silver.orders_big")
    c = spark.table("silver.customers_big")
    return (o.join(c, "customer_id")
             .groupBy("state")
             .agg(F.count("*").alias("orders"),
                  F.sum("amount").alias("sales")))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: read the plan before you tune
# MAGIC `SortMergeJoin` = both sides shuffled. `BroadcastHashJoin` = the small side is copied to every worker. `Exchange` = a shuffle. On Databricks the plan starts as `AdaptiveSparkPlan`, and AQE can still change the join at runtime.

# COMMAND ----------

orders_by_state().explain()

# find the join in the physical plan:
#   SortMergeJoin       both sides shuffled
#   BroadcastHashJoin   small side copied
# Exchange = a shuffle

# COMMAND ----------

# MAGIC %md
# MAGIC ## The checklist: change one setting, then re-measure
# MAGIC 1. **Measure the baseline.** Several runs, keep the median. Note the join type, shuffle and spill (Spark UI on classic compute, query profile on serverless).
# MAGIC 2. **Name one suspect** from the evidence.
# MAGIC 3. **Change one setting.** Only one.
# MAGIC 4. **Re-run** the same query on the same data and compute, the same number of times.
# MAGIC 5. **Compare.** Keep it only if it is faster and the results are identical. Otherwise put the old value back.
# MAGIC 6. **Write it down:** setting, old value, new value, before and after times.
# MAGIC
# MAGIC Memory trick: **One knob at a time. Then measure again.**

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: time any query the same way
# MAGIC One untimed warm-up, then the median of 5 runs. `collect()` is safe because the result is 4 rows; for a large result, write to a table instead.

# COMMAND ----------

import time, statistics

def time_it(build, runs=5):
    build().collect()          # untimed warm-up
    times = []
    for _ in range(runs):
        t0 = time.time()
        build().collect()
        times.append(time.time() - t0)
    return round(statistics.median(times), 2)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: one setting at a time (CLASSIC COMPUTE ONLY, paid)
# MAGIC Serverless (Free Edition) rejects `spark.sql.autoBroadcastJoinThreshold`, so this cell is commented out. On classic compute, uncomment and run it.
# MAGIC
# MAGIC Observed in the local Apache Spark 4.0.1 run (4 cores, median of 5 after a warm-up), not Databricks:
# MAGIC
# MAGIC | Run | One change | Join in the plan | Median |
# MAGIC |---|---|---|---|
# MAGIC | 1 | Baseline: threshold `-1`, shuffle partitions `200` | `SortMergeJoin` | 1.46 s |
# MAGIC | 2 | Threshold back to `10485760` (10 MB) | `BroadcastHashJoin` | 0.67 s |
# MAGIC | 3 | Shuffle partitions `200` to `8`, threshold kept | `BroadcastHashJoin` | 0.55 s |
# MAGIC
# MAGIC All three returned the same 4 rows: 1,250,000 orders per state (CO 37,487,500.00, NM 37,512,500.00, OK 37,500,000.00, TX 37,475,000.00 in sales). Run 2 was about 2.2x faster; run 3 about 1.2x more. On a real cluster with more data, 8 partitions could be far too few.

# COMMAND ----------

# spark.conf.set(
#     "spark.sql.autoBroadcastJoinThreshold", "-1")
# print("baseline", time_it(orders_by_state))
#
# spark.conf.set(
#     "spark.sql.autoBroadcastJoinThreshold", "10485760")
# print("broadcast", time_it(orders_by_state))
#
# spark.conf.set("spark.sql.shuffle.partitions", "8")
# print("shuffle 8", time_it(orders_by_state))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: shuffle partitions on serverless (Free Edition)
# MAGIC Works on serverless. Your baseline probably already shows a `BroadcastHashJoin` (default threshold plus AQE). `unset` puts the default (`auto`) back.

# COMMAND ----------

print("before", time_it(orders_by_state))

spark.conf.set("spark.sql.shuffle.partitions", "8")
print("shuffle 8", time_it(orders_by_state))

spark.conf.unset("spark.sql.shuffle.partitions")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 9: ask for a broadcast with a hint
# MAGIC A hint is part of the query, not a Spark config, so serverless allows it. Spark gives a broadcast hint priority even above the threshold. Observed locally with the threshold still `-1`: `BroadcastHashJoin`, 0.67 s median, same 4 rows.

# COMMAND ----------

def orders_by_state_hint():
    o = spark.table("silver.orders_big")
    c = spark.table("silver.customers_big")
    return (o.join(F.broadcast(c), "customer_id")
             .groupBy("state")
             .agg(F.count("*").alias("orders"),
                  F.sum("amount").alias("sales")))

orders_by_state_hint().explain()
print("hint", time_it(orders_by_state_hint))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 10: the same hint in SQL
# MAGIC Expected: 4 rows (CO, NM, OK, TX), 1,250,000 orders each.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT /*+ BROADCAST(c) */ c.state,
# MAGIC        COUNT(*) AS orders,
# MAGIC        SUM(o.amount) AS sales
# MAGIC FROM silver.orders_big o
# MAGIC JOIN silver.customers_big c
# MAGIC   ON o.customer_id = c.customer_id
# MAGIC GROUP BY c.state
# MAGIC ORDER BY c.state;

# COMMAND ----------

# MAGIC %md
# MAGIC ## More executors do not fix skew
# MAGIC If one customer has most of the orders, all of its rows land in one shuffle partition, and one task processes one partition no matter how many executors are free. AQE skew join handling (on by default in Databricks) splits a skewed partition in a sort merge or shuffle hash join; a partition counts as skewed when it is over 5x the median partition AND over 256 MB (defaults). If the other side is small, a broadcast join avoids the shuffle entirely.
# MAGIC
# MAGIC ## Re-measure log (copy for every change)
# MAGIC ```
# MAGIC setting:  spark.sql.autoBroadcastJoinThreshold
# MAGIC old:      -1          new: 10485760
# MAGIC before:   1.46 s      after: 0.67 s
# MAGIC join:     SortMerge -> BroadcastHash
# MAGIC results:  identical (4 rows)
# MAGIC keep it?  yes
# MAGIC ```
# MAGIC
# MAGIC ## Exam-style question (original)
# MAGIC A data engineer runs a nightly join of `orders` to `customers` on classic compute. In the Spark UI, 199 of the 200 tasks in the join stage finish in under a minute, and one task runs for 40 minutes. Most orders belong to one customer. The engineer doubles the number of workers. What is the most likely result?
# MAGIC - A) The stage finishes in about half the time, because there are twice as many executors
# MAGIC - B) Little changes, because the oversized partition is still processed by a single task
# MAGIC - C) The job fails, because the shuffle partitions no longer match the executor count
# MAGIC - D) Spark doubles `spark.sql.shuffle.partitions` automatically, which removes the skew
# MAGIC
# MAGIC Answer: **B.** Skew: the heavy customer's rows are one partition, one task. More workers only add idle slots. Fix with AQE skew join handling or by broadcasting the small side. C and D do not happen.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. The threshold is `-1`. What does that do, and which join shows up in the plan?
# MAGIC 2. On Free Edition, which of the four settings can you set, and how do you still get a broadcast join?
# MAGIC 3. Run 3 used 8 shuffle partitions and went from 0.67 s to 0.55 s. Should you use 8 everywhere in production?
# MAGIC
# MAGIC Solution: 1) Automatic broadcast joins are off, so the plan shows `SortMergeJoin` with both sides shuffled (observed 1.46 s locally). 2) Only `spark.sql.shuffle.partitions`; get a broadcast with a hint, `F.broadcast(c)` or `/*+ BROADCAST(c) */`. 3) No. 8 fit 4 local cores and a 4-row result; on a real cluster with more data it could be far too few and spill. Measure on your own data and compute, and check the results match.

# COMMAND ----------

# MAGIC %md
# MAGIC Earlier lessons: A01 https://youtu.be/PglvHIK-QmU · A02 https://youtu.be/cLrBSH5DXIQ · A03 https://youtu.be/LS0gDlRD_1g · A04 https://youtu.be/AzpWro9XjJY · A05 https://youtu.be/r70MNc5Kla8 · A06 https://youtu.be/-O0mWjGb1gI · A07 https://youtu.be/daDUswtJYTM · A08 https://youtu.be/aaQKkzPOJOw · A09 https://youtu.be/5ZNyoawWl2k
# MAGIC
# MAGIC ## Optional cleanup
# MAGIC Drops only the schema cell 1 created, with both tables inside it.

# COMMAND ----------

# spark.sql("DROP SCHEMA workspace.silver CASCADE")
