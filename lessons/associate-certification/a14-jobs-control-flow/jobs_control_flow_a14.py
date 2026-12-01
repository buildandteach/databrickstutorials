# Databricks notebook source
# MAGIC %md
# MAGIC # Jobs Control Flow: Retries, If/Else and For Each (Retry Only What Is Safe to Rerun)
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A14 · Exam guide (Aug 2026) Section 4, Working with Lakeflow Jobs (16%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered: implement control flows (retries and conditional tasks such as branching and looping) using Lakeflow Jobs for pipeline orchestration.
# MAGIC
# MAGIC On the job: the nightly `orders` job from Lesson A13 grows up. `ingest_orders` (retries: 2) -> `has_new_orders` (If/else: `new_rows > 0`) -> on true: `silver_orders` -> `gold_daily_sales` -> `land_region_files` (For each: TX, CO, OK, concurrency 3), plus `notify_on_failure` (Run if: At least one failed). The regions are the customer states in this dataset (the orders data has no store ID column).
# MAGIC
# MAGIC **Keep this notebook in the same folder as `02_silver_orders.sql`, `03_gold_daily_sales.sql` and `nightly_orders_job.json`** (clone the repo into a Git folder, or import the whole lesson folder). Cells 8 and 12 open those files by relative path.
# MAGIC
# MAGIC Free Edition works for this lesson: jobs run on serverless compute, and the jobs limit is a maximum of 5 concurrent job tasks per account. Serverless jobs auto-optimize retries by default, so Free Edition tasks can be retried even without a retry policy. Nothing in this lesson needs a paid plan.
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). It creates those NEW schemas (plus the `bronze.landing` and `gold.exports` volumes inside them). Run the cleanup cell at the end when you are done.
# MAGIC
# MAGIC Observed vs expected: the outputs quoted here were observed in a local Apache Spark 4.0.1 + open-source Delta Lake 4.0.0 run of these cells (with local stand-ins for volumes and `read_files`) and a local Python run of `check_control_flow`, not on Databricks. Lakeflow Jobs behavior (retries, If/else, Run if, For each, limits) is expected, from the Databricks docs (checked Nov 30, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## The control-flow tools
# MAGIC | Control flow | Lakeflow Jobs feature | What it does |
# MAGIC |---|---|---|
# MAGIC | Retries | Retry policy on a task | Re-runs a failed task up to a set number of times |
# MAGIC | Branching | If/else condition task | Runs the true branch or the false branch based on a comparison |
# MAGIC | Branching on failure | Run if conditions | Runs a task based on whether its dependencies succeeded or failed |
# MAGIC | Looping | For each task | Runs one nested task once per item in an input list |
# MAGIC
# MAGIC Retry facts: most job configurations have no retries by default; serverless jobs auto-optimize retries by default (uncheck **Enable serverless auto-optimization (may include additional retries)** in the Retry Policy dialog for a task that must run at most once); the interval is measured from the start of the failed run to the start of the retry; a timeout applies to each retry; Jobs API `max_retries: 0` = never, `-1` = without limit.
# MAGIC
# MAGIC `01_ingest_orders.py` (the job's ingest task) uses a `MERGE` on `order_id`, so it is safe to retry, and saves `new_rows` as a task value. `04_land_region_file.py` is the For each nested task.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: three new practice schemas
# MAGIC Stops if `workspace.bronze`, `workspace.silver` or `workspace.gold` already exists.

# COMMAND ----------

names = [r[0] for r in spark.sql(
    "SHOW SCHEMAS IN workspace").collect()]
for s in ["bronze", "silver", "gold"]:
    assert s not in names, s + " exists"

spark.sql("USE CATALOG workspace")
for s in ["bronze", "silver", "gold"]:
    spark.sql("CREATE SCHEMA " + s)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: last night's order file lands
# MAGIC A `landing` volume in `bronze` and one CSV file with four fictional orders from Nov 29, 2026.

# COMMAND ----------

spark.sql("CREATE VOLUME bronze.landing")
land = "/Volumes/workspace/bronze/landing/orders/"
dbutils.fs.mkdirs(land)
dbutils.fs.put(land + "orders_2026-11-29.csv",
  "order_id,customer_id,order_date,amount\n"
  "5001,101,2026-11-29,20.00\n"
  "5002,102,2026-11-29,35.50\n"
  "5003,103,2026-11-29,12.00\n"
  "5004,104,2026-11-29,40.00\n")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: an empty bronze table and the customers
# MAGIC The customer state is the region: 101 and 104 TX, 102 CO, 103 OK.

# COMMAND ----------

spark.sql("""CREATE TABLE bronze.orders (
  order_id INT, customer_id INT,
  order_date STRING, amount DOUBLE)""")
spark.sql("""CREATE TABLE silver.customers AS
  SELECT * FROM VALUES
    (101, 'TX'), (102, 'CO'),
    (103, 'OK'), (104, 'TX')
  AS c(customer_id, state)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: the unsafe ingest, run the way two retries would
# MAGIC Not a job run: the cell repeats the `INSERT INTO`, the way try 1, retry 1 and retry 2 would after each insert committed.
# MAGIC
# MAGIC Observed (local Spark): `rows 12, orders 4`. Every order is in bronze three times.

# COMMAND ----------

unsafe_sql = """
  INSERT INTO bronze.orders
  SELECT * FROM read_files(
    '/Volumes/workspace/bronze/landing/orders/',
    format => 'csv', header => true,
    schema => 'order_id INT, customer_id INT,
               order_date STRING, amount DOUBLE')"""

spark.sql(unsafe_sql)     # try 1, a later step fails
spark.sql(unsafe_sql)     # retry 1, fails again
spark.sql(unsafe_sql)     # retry 2 succeeds
spark.sql("""SELECT COUNT(*) AS rows,
  COUNT(DISTINCT order_id) AS orders
  FROM bronze.orders""").show()

# observed: rows 12, orders 4

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: the MERGE, as a string
# MAGIC The same `MERGE` as `01_ingest_orders.py`.

# COMMAND ----------

merge_sql = """
  MERGE INTO bronze.orders AS t
  USING (SELECT * FROM read_files(
    '/Volumes/workspace/bronze/landing/orders/',
    format => 'csv', header => true,
    schema => 'order_id INT, customer_id INT,
               order_date STRING, amount DOUBLE')) AS s
  ON t.order_id = s.order_id
  WHEN NOT MATCHED THEN INSERT *"""

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: run the safe ingest twice
# MAGIC The second call is the retry. Observed (local Spark): `4 0`, and `bronze.orders` has 4 rows.

# COMMAND ----------

def ingest_orders():
    before = spark.table("bronze.orders").count()
    spark.sql(merge_sql)
    return spark.table("bronze.orders").count() - before

spark.sql("DELETE FROM bronze.orders")
print(ingest_orders(), ingest_orders())

# observed: 4 0   (bronze.orders: 4 rows)

# COMMAND ----------

# MAGIC %md
# MAGIC ## If/else condition task
# MAGIC Operators: `==`, `!=`, `>`, `>=`, `<`, `<=`. Operands: a fixed value, a job parameter such as `{{job.parameters.run_mode}}`, or a task value such as `{{tasks.ingest_orders.values.new_rows}}` (set with `dbutils.jobs.taskValues.set()`, valid JSON, max 48 KiB).
# MAGIC
# MAGIC - `==` and `!=` compare as strings: `12.0 == 12` is false.
# MAGIC - `>`, `>=`, `<` and `<=` compare as numbers: `12.0 >= 12` is true.
# MAGIC
# MAGIC UI: add the If/else condition task, select it, click **Add task**; Depends on defaults to `has_new_orders (true)`, choose `(false)` for the false branch. Jobs API: `"depends_on": [{"task_key": "has_new_orders", "outcome": "true"}]`. An If/else task fails if the upstream task that provides its condition value is disabled.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: a model of the documented comparison rules
# MAGIC Plain Python, not Databricks. Observed: `False True`, then `True False`.

# COMMAND ----------

def if_else(left, op, right):
    if op in ("==", "!="):           # strings
        same = str(left) == str(right)
        return same if op == "==" else not same
    l, r = float(left), float(right)  # numbers
    return {">": l > r, ">=": l >= r,
            "<": l < r, "<=": l <= r}[op]
print(if_else("12.0", "==", "12"),
      if_else("12.0", ">=", "12"))
print(if_else(4, ">", 0), if_else(0, ">", 0))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Run if: the fail path
# MAGIC `notify_on_failure` depends on `ingest_orders`, `silver_orders`, `gold_daily_sales` and `land_region_files`, with Run if **At least one failed**. Good night: Excluded (skipped). Quiet night: the skipped true branch is Excluded, and Excluded upstream tasks count as successful for Run if, so the alert stays quiet. Ingest fails after both retries: the notification runs. Retries come first, then the fail path.
# MAGIC
# MAGIC ## For each: loop in the graph, not in the notebook
# MAGIC A loop inside one notebook (`for region in ["TX", "CO", "OK"]: land_region_file(region)`) gives one task, one status and one retry for all regions. A For each task instead: **Inputs** `["TX", "CO", "OK"]` (or a task value or job parameter), **Concurrency** (default 1), one nested task (any standard task type, not another For each) that reads `{{input}}` (`{{input.field}}` for a list of objects). Downstream tasks depend on the For each task itself. Typed inputs max 5,000 characters; a task value reference up to 48 KB.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: silver, gold, and an exports volume
# MAGIC Runs the same two `.sql` files as Lesson A13. Observed (local Spark): `2026-11-29`, 4 orders, 107.50 in sales.

# COMMAND ----------

spark.sql(open("02_silver_orders.sql").read())
spark.sql(open("03_gold_daily_sales.sql").read())
spark.table("gold.daily_sales").show()
# observed: 2026-11-29  orders 4  sales 107.50

spark.sql("CREATE VOLUME gold.exports")
EXPORTS = "/Volumes/workspace/gold/exports/daily_sales/"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 9: `land_region_file`, run TX twice
# MAGIC The nested notebook's query as a function. The second call is a retry of one iteration; it overwrites the same folder.

# COMMAND ----------

def land_region_file(region):
    (spark.sql("""SELECT o.order_date,
        COUNT(*) AS orders, SUM(o.amount) AS sales
        FROM silver.orders o JOIN silver.customers c
        USING (customer_id) WHERE c.state = :region
        GROUP BY o.order_date""", args={"region": region})
      .write.mode("overwrite").option("header", True)
      .csv(EXPORTS + f"region={region}"))
land_region_file("TX"); land_region_file("TX")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 10: each region's file
# MAGIC Observed (local Spark): TX 2 orders 60.00, CO 1 order 35.50, OK 1 order 12.00. TX still has 2 orders, so the retry was harmless. In the job, the For each task runs one iteration per region.

# COMMAND ----------

for r in ["TX", "CO", "OK"]:
    if r != "TX":
        land_region_file(r)
    print(r, spark.read.option("header", True)
          .csv(EXPORTS + f"region={r}").collect())

# observed: TX 2026-11-29  orders 2  sales 60.00
#           CO 2026-11-29  orders 1  sales 35.50
#           OK 2026-11-29  orders 1  sales 12.00

# COMMAND ----------

# MAGIC %md
# MAGIC ## The checklist: retry-and-branch review
# MAGIC 1. **Idempotent retries.** If a task with retries runs twice, is the result the same? If not, fix the task (MERGE on a key, COPY INTO, Auto Loader, overwrite one partition) or remove the retries. On serverless, also decide whether auto-optimization retries are acceptable.
# MAGIC 2. **Branch in the graph.** Decisions go in an If/else condition task that reads a task value or job parameter. Check which tasks hang off the true and the false outcome.
# MAGIC 3. **Fail path.** One task with Run if At least one failed (or All failed) that tells someone. It runs only after the retries are used up.
# MAGIC 4. **Loop grain.** One For each iteration per independent unit, such as one region or one table, so it can fail and be retried alone.
# MAGIC 5. **Concurrency.** For each concurrency plus everything else running in the account stays at 5 or fewer on Free Edition.
# MAGIC
# MAGIC Memory trick: **Safe to rerun, safe to retry.** And branch and loop in the graph, not in the notebook.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 11: `check_control_flow`, a reusable check before you save a job
# MAGIC Checks points 1, 3 and 5 (plus a true branch on every If/else and unknown dependencies). Plain Python. It does not call Databricks.

# COMMAND ----------

def check_control_flow(tasks, idempotent,
                       max_parallel=5):
    problems = []
    keys = {t["task_key"] for t in tasks}
    nested = [t["for_each_task"]["task"]
              for t in tasks if "for_each_task" in t]
    for t in list(tasks) + nested:
        if (t.get("max_retries", 0) != 0
                and t["task_key"] not in idempotent):
            problems.append(f"{t['task_key']} retries"
                            " but is not idempotent")
    for t in tasks:
        fe = t.get("for_each_task")
        if fe and fe.get("concurrency", 1) > max_parallel:
            problems.append(f"{t['task_key']} runs "
                f"{fe['concurrency']} iterations at once")
        if "condition_task" in t:
            outcomes = {d.get("outcome") for u in tasks
                for d in u.get("depends_on", [])
                if d["task_key"] == t["task_key"]}
            if "true" not in outcomes:
                problems.append(f"{t['task_key']} has no"
                                " task on its true branch")
    if not any(t.get("run_if") in
               ("AT_LEAST_ONE_FAILED", "ALL_FAILED")
               for t in tasks):
        problems.append("no fail path: add a task"
                        " that runs when something fails")
    for t in tasks:
        for d in t.get("depends_on", []):
            if d["task_key"] not in keys:
                problems.append(f"{t['task_key']} depends"
                    f" on unknown task {d['task_key']}")
    return problems

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 12: check the job file, then two broken copies
# MAGIC Observed (local Python run): `[]`; `['ingest_orders retries but is not idempotent']`; `['land_region_files runs 8 iterations at once', 'no fail path: add a task that runs when something fails']`.

# COMMAND ----------

import copy, json
tasks = json.load(open("nightly_orders_job.json"))["tasks"]
safe = {"ingest_orders", "land_region_file"}
print(check_control_flow(tasks, safe))
print(check_control_flow(tasks, {"land_region_file"}))
broken = copy.deepcopy(tasks[:-1])      # no notify task
broken[4]["for_each_task"]["concurrency"] = 8
print(check_control_flow(broken, safe))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Build the real job (optional, Free Edition)
# MAGIC 1. Put `01_ingest_orders`, `02_silver_orders.sql`, `03_gold_daily_sales.sql`, `04_land_region_file` and `05_notify_on_failure` in `/Workspace/Shared/a14/` (or edit the paths in `nightly_orders_job.json`).
# MAGIC 2. Replace `WAREHOUSE_ID` with your SQL warehouse ID (Free Edition includes one 2X-Small serverless SQL warehouse).
# MAGIC 3. Create the job from the JSON (Jobs API or the job's JSON editor), or build the same tasks in the Jobs UI: Retries on `ingest_orders`, an If/else condition task, a For each task with concurrency 3, and Run if At least one failed on `notify_on_failure`.
# MAGIC 4. Run it twice. The second run's `has_new_orders` should be false (no new rows), so the true branch is skipped.
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC A nightly job's `ingest_orders` task runs `INSERT INTO bronze.orders` from the night's order files and has a retry policy of 2 retries. Some mornings, last night's orders appear twice in `bronze.orders`. The run history shows that on those nights `ingest_orders` failed once in a later step and then succeeded on a retry. What is the best fix?
# MAGIC - A) Raise the retries to 5 so the task always succeeds on the first night
# MAGIC - B) Make the ingest idempotent, for example a MERGE on `order_id`, and keep the retries
# MAGIC - C) Move the ingest into a For each task with a concurrency of 1
# MAGIC - D) Set the downstream tasks' Run if to All done
# MAGIC
# MAGIC Answer: **B.** A retry re-runs the whole task, and the first attempt's insert had already committed. A MERGE on `order_id` inserts only orders that are not in the table yet, so a retry is harmless.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. An If/else task checks `{{job.parameters.batch_size}} == 12` and the parameter is `12.0`. True or false?
# MAGIC 2. A For each task has no Concurrency set. How many iterations run at the same time?
# MAGIC 3. `publish_exports` must wait for every iteration of `land_region_files`. What should it depend on?
# MAGIC
# MAGIC Solution: 1) False: `==` and `!=` compare as strings. 2) One: concurrency defaults to 1. 3) The For each task `land_region_files`, not the nested task `land_region_file`.

# COMMAND ----------

# MAGIC %md
# MAGIC Earlier lessons: A12 https://youtu.be/lCCwwExn9Gk · A13 Lakeflow Jobs tasks and dependencies (folder `a13-lakeflow-jobs-tasks-dependencies`)
# MAGIC
# MAGIC ## Optional cleanup
# MAGIC Drops only the three schemas cell 1 created, with every table and volume inside them.

# COMMAND ----------

# for s in ["gold", "silver", "bronze"]:
#     spark.sql(f"DROP SCHEMA workspace.{s} CASCADE")
