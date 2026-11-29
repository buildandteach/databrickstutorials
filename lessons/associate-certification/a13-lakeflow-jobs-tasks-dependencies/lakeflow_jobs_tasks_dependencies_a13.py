# Databricks notebook source
# MAGIC %md
# MAGIC # Lakeflow Jobs: Tasks and Dependencies (Wire the Task Graph So Gold Waits for Silver)
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A13 · Exam guide (Aug 2026) Section 4, Working with Lakeflow Jobs (16%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered: configure common tasks (notebook, SQL query, dashboard, and pipeline tasks) and their dependencies using Lakeflow Jobs and its directed acyclic graph (DAG) task graph.
# MAGIC
# MAGIC On the job: a nightly `orders` job runs `ingest_orders` (Notebook) -> `silver_orders` (SQL file) -> `gold_daily_sales` (SQL file) -> `refresh_sales_dashboard` (Dashboard). If `gold_daily_sales` depends only on `ingest_orders`, it can start at the same time as `silver_orders`, read `silver.orders` before it is rewritten, and leave a green run with stale gold.
# MAGIC
# MAGIC **Keep this notebook in the same folder as `02_silver_orders.sql`, `03_gold_daily_sales.sql` and `nightly_orders_job.json`** (clone the repo into a Git folder, or import the whole lesson folder). Cells 3 and 8 open those files by relative path.
# MAGIC
# MAGIC Free Edition works for this lesson: jobs run on serverless compute, and the included 2X-Small serverless SQL warehouse runs SQL and dashboard tasks. Free Edition jobs limit: a maximum of 5 concurrent job tasks per account (tasks running at the same time, across all your jobs), not a cap on tasks per job. Classic jobs compute and pro SQL warehouses are paid-plan options.
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). It creates those NEW schemas and everything else lives inside them. Run the cleanup cell at the end when you are done.
# MAGIC
# MAGIC Observed vs expected: the outputs quoted here were observed in a local Apache Spark 4.0.1 + open-source Delta Lake 4.0.0 run of these cells and a local Python run of `check_dag`, not on Databricks. Lakeflow Jobs behavior (Depends on, Run if, task types, limits) is expected, from the Databricks docs (checked Nov 29, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## The four task types the exam names
# MAGIC | Task type | What it runs | Compute it needs |
# MAGIC |---|---|---|
# MAGIC | Notebook | A notebook, for example a Python ingest step | Serverless (the only option on Free Edition) or classic jobs compute (paid plans) |
# MAGIC | SQL | A saved SQL query, a SQL alert, or a `.sql` file (several statements separated by semicolons) | A serverless or pro SQL warehouse |
# MAGIC | Dashboard | Refreshes a published dashboard and can email a snapshot to subscribers | A serverless or pro SQL warehouse. If you pick none, it uses the dashboard's default warehouse |
# MAGIC | Pipeline | Starts one update of an existing Lakeflow pipeline, optionally a full refresh | The pipeline's own settings. The pipeline definition owns its source code and compute |
# MAGIC
# MAGIC - Jobs define relationships between **tasks** (procedural). Pipelines work out relationships between **datasets** (declarative).
# MAGIC - A dashboard task needs a **published** dashboard; the person configuring it needs at least CAN VIEW.
# MAGIC - A pipeline runs one update at a time, so a job with a pipeline task is capped to a single concurrent run.
# MAGIC - Depends on only shows up with two or more tasks. A new task added while another is selected depends on the selected one by default.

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
# MAGIC ## Cell 2: night one, ingest into `bronze.orders`
# MAGIC Three fictional orders from Nov 27, 2026. The row with no `order_id` is dropped by silver.

# COMMAND ----------

spark.sql("""CREATE TABLE bronze.orders (
  order_id INT, customer_id INT,
  order_date STRING, amount DOUBLE)""")
spark.sql("""INSERT INTO bronze.orders VALUES
  (5001, 101, '2026-11-27', 20.00),
  (5002, 102, '2026-11-27', 35.50),
  (NULL, 103, '2026-11-27', 9.99)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: night one in the right order
# MAGIC Reads the same two `.sql` files the job's SQL tasks run, then runs silver, then gold.
# MAGIC
# MAGIC Observed (local Spark): one row, `2026-11-27`, 2 orders, 55.50 in sales.

# COMMAND ----------

silver_sql = open("02_silver_orders.sql").read()
gold_sql = open("03_gold_daily_sales.sql").read()

spark.sql(silver_sql)          # silver_orders
spark.sql(gold_sql)            # gold_daily_sales
spark.table("gold.daily_sales").show()

# observed: 2026-11-27  orders 2  sales 55.50

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: night two, new orders land in bronze
# MAGIC `01_ingest_orders` inserts this same batch when the job runs. The `-5.00` row is dropped by silver.

# COMMAND ----------

spark.sql("""INSERT INTO bronze.orders VALUES
  (5003, 101, '2026-11-28', 12.00),
  (5004, 104, '2026-11-28', 40.00),
  (5005, 102, '2026-11-28', -5.00)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: what the broken graph allows (gold first)
# MAGIC Not a job run: the statements run in the bad order on purpose. Both succeed, but gold has no `2026-11-28` row. That is a green run with stale gold.
# MAGIC
# MAGIC Observed (local Spark): still only `2026-11-27`, 2 orders, 55.50.

# COMMAND ----------

spark.sql(gold_sql)            # gold_daily_sales
spark.sql(silver_sql)          # silver_orders
spark.table("gold.daily_sales").show()

# observed: 2026-11-27  orders 2  sales 55.50
# no error, and no 2026-11-28 row: stale gold

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: the fixed order, silver then gold
# MAGIC Observed (local Spark): `2026-11-27` 2 orders 55.50 and `2026-11-28` 2 orders 52.00.

# COMMAND ----------

spark.sql(silver_sql)          # silver_orders
spark.sql(gold_sql)            # gold_daily_sales
spark.table("gold.daily_sales") \
     .orderBy("order_date").show()

# observed: 2026-11-27  orders 2  sales 55.50
#           2026-11-28  orders 2  sales 52.00

# COMMAND ----------

# MAGIC %md
# MAGIC ## The fix in the job: gold depends on silver
# MAGIC ```text
# MAGIC broken: ingest_orders --> silver_orders
# MAGIC         ingest_orders --> gold_daily_sales --> refresh_sales_dashboard
# MAGIC fixed:  ingest_orders --> silver_orders --> gold_daily_sales --> refresh_sales_dashboard
# MAGIC ```
# MAGIC Jobs UI: select `gold_daily_sales`, open **Depends on**, remove `ingest_orders`, add `silver_orders`, click **Save task**. In the Jobs API JSON (`nightly_orders_job.json` in this folder) each task has a `depends_on` list. Retries do not fix the broken graph (nothing failed), and a bigger SQL warehouse does not either (order, not speed).
# MAGIC
# MAGIC If silver and gold were tables in one Lakeflow pipeline, a single pipeline task (`"pipeline_task": {"pipeline_id": "PIPELINE_ID"}`) would replace the two SQL tasks, and the pipeline would order silver before gold itself.
# MAGIC
# MAGIC ## Run if
# MAGIC | Run if | Runs when | If not met |
# MAGIC |---|---|---|
# MAGIC | All succeeded (default) | every dependency succeeded | `Upstream failed` |
# MAGIC | At least one succeeded | at least one succeeded | `Upstream failed` |
# MAGIC | None failed | none failed, at least one ran | `Upstream failed` |
# MAGIC | All done | every dependency finished, whatever the result | (always runs) |
# MAGIC | At least one failed | at least one failed | `Excluded` (skipped) |
# MAGIC | All failed | all failed | `Excluded` (skipped) |
# MAGIC
# MAGIC Memory trick: **No line, no wait.** If there is no dependency line into a task, it does not wait.
# MAGIC
# MAGIC ## The checklist: before you save a job
# MAGIC 1. **Task type.** Notebook for Python ingest, SQL for queries and `.sql` files, Dashboard for a published dashboard refresh, Pipeline for a Lakeflow pipeline update.
# MAGIC 2. **Dependency.** For every task, name the table it reads and make the task that writes that table one of its dependencies.
# MAGIC 3. **Compute.** Notebook tasks on serverless (or jobs compute on paid plans). SQL and dashboard tasks on a serverless or pro SQL warehouse. Pipeline tasks use the pipeline's settings.
# MAGIC 4. **Task count.** On Free Edition, keep tasks that can run at the same time at 5 or fewer (per account, so other running jobs count too). Databricks documents a general limit of 1,000 tasks per job.
# MAGIC 5. **Run if.** All succeeded for the main path. All done or At least one failed only for cleanup or alert tasks.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: `check_dag`, a reusable check before you save a job
# MAGIC Plain Python. It does not call Databricks.

# COMMAND ----------

def check_dag(tasks, must_wait=None, max_parallel=5):
    keys = {t["task_key"] for t in tasks}
    deps = {t["task_key"]: [d["task_key"]
            for d in t.get("depends_on", [])]
            for t in tasks}
    problems = [f"{k} depends on unknown task {d}"
                for k, ds in deps.items()
                for d in ds if d not in keys]
    depth = {}
    def level(k, path=()):
        if k in path:
            raise ValueError(
                "cycle: " + " -> ".join(path + (k,)))
        if k not in depth:
            ups = [level(d, path + (k,))
                   for d in deps[k] if d in keys]
            depth[k] = 1 + max(ups, default=0)
        return depth[k]
    for k in keys:
        level(k)
    widest = max(list(depth.values()).count(n)
                 for n in set(depth.values()))
    if widest > max_parallel:
        problems.append(
            f"{widest} tasks can start together"
            " (Free Edition runs 5 at once)")
    def upstream(k):
        out = set()
        for d in deps.get(k, []):
            out |= {d} | upstream(d)
        return out
    for task, before in (must_wait or {}).items():
        if before not in upstream(task):
            problems.append(
                f"{task} does not wait for {before}")
    return problems

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: check the job file, then a broken copy
# MAGIC Observed (local Python run): broken `['gold_daily_sales does not wait for silver_orders']`, fixed `[]`.

# COMMAND ----------

import copy, json
job = json.load(open("nightly_orders_job.json"))
fixed = job["tasks"]
broken = copy.deepcopy(fixed)
broken[2]["depends_on"] = [
    {"task_key": "ingest_orders"}]
rule = {"gold_daily_sales": "silver_orders"}
print(check_dag(broken, must_wait=rule))
print(check_dag(fixed, must_wait=rule))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 9: a fan-out that asks for six at once
# MAGIC Observed: `['6 tasks can start together (Free Edition runs 5 at once)']`. Chain some loads, or use a For each task with a concurrency of 5 or less (Lesson A14). Tasks at the same level are only the ones that *can* start together, so treat the count as a quick warning.

# COMMAND ----------

wide = [{"task_key": "ingest_orders"}] + [
    {"task_key": f"load_{s}",
     "depends_on": [{"task_key": "ingest_orders"}]}
    for s in ["tx", "co", "ok", "nm", "az", "nv"]]
print(check_dag(wide))

# ['6 tasks can start together
#   (Free Edition runs 5 at once)']

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 10: loops are rejected
# MAGIC A job graph cannot have a cycle. Observed: `ValueError` with a message like `cycle: a -> b -> a`.

# COMMAND ----------

loop = [{"task_key": "a", "depends_on": [{"task_key": "b"}]},
        {"task_key": "b", "depends_on": [{"task_key": "a"}]}]
try:
    check_dag(loop)
except ValueError as e:
    print(e)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Build the real job (optional, Free Edition)
# MAGIC 1. Put `01_ingest_orders`, `02_silver_orders.sql` and `03_gold_daily_sales.sql` in `/Workspace/Shared/a13/` (or edit the paths in `nightly_orders_job.json`).
# MAGIC 2. Replace `WAREHOUSE_ID` with your SQL warehouse ID. For the dashboard task, publish a dashboard on `gold.daily_sales` and replace `DASHBOARD_ID`, or delete that task.
# MAGIC 3. Create the job from the JSON (Jobs API or the job's JSON editor), or wire the same four tasks in the Jobs UI with **Depends on**.
# MAGIC 4. Run it and check the graph: each task starts only after the task it depends on succeeds.
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC A data engineer adds a `notify_on_failure` task to the nightly orders job. It depends on `silver_orders` and `gold_daily_sales` and should run only when at least one of them fails. On a good night it should not run. Which Run if condition should the engineer choose?
# MAGIC - A) All succeeded
# MAGIC - B) All done
# MAGIC - C) At least one failed
# MAGIC - D) None failed
# MAGIC
# MAGIC Answer: **C.** At least one failed runs the task when any of its dependencies failed. When nothing failed, the task is marked `Excluded` and skipped. A runs only on good nights, B every night, D only when nothing failed.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Two tasks have no dependency path between them, and the tasks they depend on have succeeded. What can happen?
# MAGIC 2. On Free Edition, is the limit 5 tasks in each job? What exactly does it limit?
# MAGIC 3. Silver and gold are defined as tables in one Lakeflow pipeline. How should the nightly job run them?
# MAGIC
# MAGIC Solution: 1) They can run at the same time; only a dependency makes one task wait. 2) No. Free Edition allows a maximum of 5 concurrent job tasks per account: tasks running at once, across all your jobs, not a per-job task count. 3) Add one pipeline task for the pipeline; inside the pipeline, Databricks orders silver before gold.

# COMMAND ----------

# MAGIC %md
# MAGIC Earlier lessons: A10 https://youtu.be/SfraZYqXsy4 · A11 https://youtu.be/elC06n1aVz0 · A12 https://youtu.be/lCCwwExn9Gk
# MAGIC
# MAGIC ## Optional cleanup
# MAGIC Drops only the three schemas cell 1 created, with every table inside them.

# COMMAND ----------

# for s in ["gold", "silver", "bronze"]:
#     spark.sql(f"DROP SCHEMA workspace.{s} CASCADE")
