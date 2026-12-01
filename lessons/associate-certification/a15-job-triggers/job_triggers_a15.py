# Databricks notebook source
# MAGIC %md
# MAGIC # Job Triggers: Scheduled, File Arrival and Table Update (Let the Data Start the Job)
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A15 · Exam guide (Aug 2026) Section 4, Working with Lakeflow Jobs (16%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objectives covered:
# MAGIC - Implement job schedules using Lakeflow Jobs with an understanding of trigger types (scheduled, file arrival, and table update).
# MAGIC - Choose between time-based and data-driven triggers based on data availability and pipeline dependencies.
# MAGIC
# MAGIC On the job: a vendor drops the night's `orders` CSV files into `/Volumes/workspace/bronze/landing/orders/`, usually around 1:30 AM. A 2:00 AM schedule runs before the files on late nights, loads nothing and ends green. The fix splits the work into two jobs, each started by the data it needs:
# MAGIC
# MAGIC ```text
# MAGIC Job 1  orders_ingest   trigger: File arrival on /Volumes/workspace/bronze/landing/orders/
# MAGIC        ingest_orders --> silver_orders              (writes workspace.silver.orders)
# MAGIC Job 2  orders_gold     trigger: Table update on workspace.silver.orders
# MAGIC        gold_daily_sales --> refresh_sales_dashboard
# MAGIC ```
# MAGIC
# MAGIC **Keep this notebook in the same folder as `02_silver_orders.sql`, `03_gold_daily_sales.sql`, `orders_ingest_job.json` and `orders_gold_job.json`** (clone the repo into a Git folder, or import the whole lesson folder). Cells 5, 8 and 15 open those files by relative path.
# MAGIC
# MAGIC Free Edition works for this lesson: the Free Edition limitations page lists a jobs limit of 5 concurrent job tasks per account and does not list job triggers as unsupported (checked Dec 1, 2026). The file arrival trigger here watches a volume in the `workspace` catalog. **Paid plans only:** external locations and file events need custom storage, which Free Edition does not support, so a Free Edition table update trigger can monitor at most 10 tables (more than 10 needs file events), and file arrival triggers there run without file events (at most 50 such jobs per workspace, up to 10,000 files in the monitored path).
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). It creates those NEW schemas (plus the `bronze.landing` volume). Run the cleanup cell at the end when you are done.
# MAGIC
# MAGIC Observed vs expected: the outputs quoted here were observed in a local Apache Spark 4.0.1 + open-source Delta Lake 4.0.0 run of these cells (with local stand-ins for volumes, `read_files` and `dbutils`) and a local Python run of the timing model and `choose_trigger`, not on Databricks. Lakeflow Jobs trigger behavior and limits are expected, from the Databricks docs (checked Dec 1, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Trigger types
# MAGIC | Trigger type | Starts a run when | Kind |
# MAGIC |---|---|---|
# MAGIC | Scheduled | A clock time or interval arrives | Time-based |
# MAGIC | File arrival | New files land in a monitored Unity Catalog volume or external location | Data-driven |
# MAGIC | Table update | A monitored source table is updated | Data-driven |
# MAGIC | Continuous | The previous run finishes or fails, so the job is always running | Always on |
# MAGIC | None (manual) | You click **Run now** or another tool starts it | Manual |
# MAGIC
# MAGIC Add a trigger in the job's **Schedules & Triggers** section with **Add trigger**, or with the `schedule`, `trigger` or `continuous` fields in the Jobs API. Model update and job completion triggers also exist (both Beta).
# MAGIC
# MAGIC **Scheduled:** Simple (interval and unit; the scheduler picks the first run time) or Advanced (period, start time, time zone; **Show Cron Syntax** for Quartz cron, seconds field first: 2:00 AM daily = `0 0 2 * * ?`). At least 10 seconds between scheduled runs; daylight saving time can skip or delay an hourly job (use UTC for every hour in absolute time); runs can start up to several minutes late.
# MAGIC
# MAGIC ```json
# MAGIC {"schedule": {"quartz_cron_expression": "0 0 2 * * ?",
# MAGIC               "timezone_id": "UTC",
# MAGIC               "pause_status": "UNPAUSED"}}
# MAGIC ```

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
# MAGIC ## Cell 2: the landing volume and an empty bronze table
# MAGIC `/Volumes/workspace/bronze/landing/orders/` is the folder the file arrival trigger watches.

# COMMAND ----------

spark.sql("CREATE VOLUME bronze.landing")
land = "/Volumes/workspace/bronze/landing/orders/"
dbutils.fs.mkdirs(land)

spark.sql("""CREATE TABLE bronze.orders (
  order_id INT, customer_id INT,
  order_date STRING, amount DOUBLE)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: the safe ingest from Lesson A14
# MAGIC A `MERGE` on `order_id`: a rerun inserts only orders that are not in `bronze.orders` yet. The same code is in `01_ingest_orders.py`.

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
# MAGIC ## Cell 4: helpers
# MAGIC `ingest_orders()` returns the number of new rows, `land_file()` writes a CSV file into the landing folder the way the vendor would, `run_sql_file()` runs the Lesson A13 silver and gold SQL files.

# COMMAND ----------

def ingest_orders():
    before = spark.table("bronze.orders").count()
    spark.sql(merge_sql)
    return spark.table("bronze.orders").count() - before

HEADER = "order_id,customer_id,order_date,amount\n"

def land_file(name, rows, overwrite=False):
    body = HEADER + "\n".join(rows) + "\n"
    dbutils.fs.put(land + name, body, overwrite)

def run_sql_file(f):
    spark.sql(open(f).read())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: night one, the file is on time
# MAGIC Four fictional orders from Nov 29, 2026. Observed (local Spark): `4`.

# COMMAND ----------

land_file("orders_2026-11-29.csv", [
    "5001,101,2026-11-29,20.00",
    "5002,102,2026-11-29,35.50",
    "5003,103,2026-11-29,12.00",
    "5004,104,2026-11-29,40.00"])
print(ingest_orders())
run_sql_file("02_silver_orders.sql")

# observed: 4

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: night two, 2:00 AM, the schedule fires
# MAGIC Not a job run: the cell is what the 2:00 AM scheduled run would do. The vendor is late, so there are no new files. Observed (local Spark): `0`, and no error, so the run would end green.

# COMMAND ----------

# Nov 30, 2:00 AM. The vendor is late.
# No new files in the landing folder yet.
print(ingest_orders())

# observed: 0
# no error: the run would end green

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: 2:40 AM, the late files land
# MAGIC Three files at once, two orders each. Every name has the date and a part number, so every file is new.

# COMMAND ----------

land_file("orders_2026-11-30_01.csv", [
    "5005,101,2026-11-30,25.00",
    "5006,102,2026-11-30,18.50"])
land_file("orders_2026-11-30_02.csv", [
    "5007,103,2026-11-30,30.00",
    "5008,104,2026-11-30,22.00"])
land_file("orders_2026-11-30_03.csv", [
    "5009,101,2026-11-30,15.00",
    "5010,102,2026-11-30,9.50"])

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: the run the new files would start
# MAGIC Observed (local Spark): `6`; gold `2026-11-29` 4 orders 107.50 and `2026-11-30` 6 orders 120.00. With a file arrival trigger, this run starts minutes after 2:40 AM, not the next night.

# COMMAND ----------

print(ingest_orders())
run_sql_file("02_silver_orders.sql")
run_sql_file("03_gold_daily_sales.sql")
spark.sql("""SELECT * FROM gold.daily_sales
  ORDER BY order_date""").show()

# observed: 6
# 2026-11-29   orders 4   sales 107.50
# 2026-11-30   orders 6   sales 120.00

# COMMAND ----------

# MAGIC %md
# MAGIC ## File arrival triggers
# MAGIC UI: open the job, **Add trigger**, Trigger type **File arrival**, enter the storage location, optionally the advanced options, **Test connection**, **Save**. You need `READ` on the storage location and CAN MANAGE on the job, and Unity Catalog must be enabled.
# MAGIC
# MAGIC ```json
# MAGIC {"trigger": {"pause_status": "UNPAUSED",
# MAGIC              "file_arrival": {
# MAGIC                "url": "/Volumes/workspace/bronze/landing/orders/",
# MAGIC                "wait_after_last_change_seconds": 60}}}
# MAGIC ```
# MAGIC
# MAGIC - Checks for new files about every minute (best effort), in all subfolders of the path, recursively.
# MAGIC - The path is the root or a subpath of a volume or external location. No wildcards such as `*` or `?`.
# MAGIC - Only **new** files start runs. Overwriting an existing file with the same name does not (exception: locations with file events, when the file's metadata is older than the retention period). Use unique file names, such as a date in the name.
# MAGIC - Without file events: at most 50 jobs with a file arrival trigger on such locations per workspace, and up to 10,000 files in the monitored path.
# MAGIC - No cost beyond the cloud provider's cost of listing the files.
# MAGIC - **Wait after last change in seconds** (debounce): wait this long after the newest file; each new file resets the timer. `60` = one run per batch.
# MAGIC - **Minimum time between triggers in seconds** (cooldown): `900` = at most one run every 15 minutes.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 9: a model of the documented timing rules
# MAGIC Plain Python, not Databricks. Times in seconds; the trigger checks every `poll` seconds; runs are treated as instant. Real checks are best effort, so this is a model, not a promise.

# COMMAND ----------

def runs_started(arrivals, wait=0, cooldown=0,
                 poll=60):
    """Seconds. Checks every poll seconds.
    A model of the docs, not Databricks."""
    runs, done = [], -1
    end = max(arrivals) + wait + cooldown + 2 * poll
    for t in range(0, end, poll):
        new = [a for a in arrivals if done < a <= t]
        if not new or t - max(new) < wait:
            continue
        if runs and t - runs[-1] < cooldown:
            continue
        runs.append(t)
        done = t
    return runs

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 10: the three late files, with and without a wait
# MAGIC Observed (local Python): `[60, 120]` (two runs, the first with only 2 of the 3 files), `[180]` (one run at 2:43:00 AM), `[180, 1080]` (an extra file at 2:45 AM waits for the 15-minute cooldown, until 2:58 AM).

# COMMAND ----------

late = [50, 58, 66]    # seconds after 2:40:00 AM
print(runs_started(late))
print(runs_started(late, wait=60))
print(runs_started(late + [300], wait=60,
                   cooldown=900))

# observed: [60, 120]   2 runs, the 1st has 2 files
#           [180]       1 run at 2:43:00 AM
#           [180, 1080] an extra file waits: 2:58

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 11: same name, no new file
# MAGIC The vendor re-sends file 03 with the same name. We only list the folder here; this is not the trigger. Observed (local stand-in): `[]`. On a location without file events, that overwrite does not start a run.

# COMMAND ----------

before = {f.name for f in dbutils.fs.ls(land)}
land_file("orders_2026-11-30_03.csv", [
    "5009,101,2026-11-30,15.00",
    "5010,102,2026-11-30,9.50"], overwrite=True)
after = {f.name for f in dbutils.fs.ls(land)}
print(sorted(after - before))

# observed: []   the vendor re-sent file 03

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 12: a new name, a new file
# MAGIC Observed (local Spark): `['orders_2026-12-01_01.csv']`, then `1` new row. The trigger only says "new files are here"; the MERGE loads only the new rows. The docs also suggest Auto Loader (Lesson A04) for the files that started the run.

# COMMAND ----------

land_file("orders_2026-12-01_01.csv", [
    "5011,103,2026-12-01,14.00"])
now = {f.name for f in dbutils.fs.ls(land)}
print(sorted(now - after))
print(ingest_orders())

# observed: ['orders_2026-12-01_01.csv']
#           1

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table update triggers
# MAGIC UI: open the job, **Add trigger**, Trigger type **Table update**, add the tables under **Tables**, **Test trigger**, **Save**. With more than one table, **Trigger when**: **Any table is updated** (`ANY_UPDATED`) or **All tables are updated** (`ALL_UPDATED`).
# MAGIC
# MAGIC ```json
# MAGIC {"trigger": {"pause_status": "UNPAUSED",
# MAGIC              "table_update": {
# MAGIC                "table_names": ["workspace.silver.orders"],
# MAGIC                "condition": "ANY_UPDATED"}}}
# MAGIC ```
# MAGIC
# MAGIC - Monitors Unity Catalog managed Delta and Iceberg tables, external Delta tables, materialized views, streaming tables, and views that depend on supported tables.
# MAGIC - Up to 25 tables per trigger; more than 10 requires file events on every monitored table (paid plans; see the Free Edition note at the top).
# MAGIC - The job's **Run as** identity needs `SELECT` on each monitored table, plus `USE CATALOG` and `USE SCHEMA`. Without it, the trigger fails to evaluate and the job does not run.
# MAGIC - Same two advanced options (**Minimum time between triggers**, **Wait after last change**).
# MAGIC - The run can read which tables changed: `{{job.trigger.table_update.updated_tables}}`.
# MAGIC
# MAGIC Why a separate gold job? When `silver.orders` has more than one writer (a manual backfill, another team's job), gold should follow the table, not one particular job.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 13: every write is a new table version
# MAGIC Observed (local Delta Lake): version 1 and version 0, both `CREATE OR REPLACE TABLE AS SELECT` (night two and night one). A table update trigger on `silver.orders` sees each new commit (expected, from the docs).

# COMMAND ----------

spark.sql("DESCRIBE HISTORY silver.orders") \
    .select("version", "operation") \
    .show(truncate=False)

# observed:
# version 1   CREATE OR REPLACE TABLE AS SELECT
# version 0   CREATE OR REPLACE TABLE AS SELECT

# COMMAND ----------

# MAGIC %md
# MAGIC ## Continuous, multiple triggers, concurrency
# MAGIC - **Continuous:** a new run starts as soon as the previous one finishes or fails; for always-on streaming. One running instance; under 60 seconds between runs; no task dependencies or retry policies (the whole job retries with exponential backoff; **Task retry mode** defaults to **On failure**). On serverless (all Free Edition has), use bounded streaming triggers such as `Trigger.AvailableNow`; time-based streaming triggers are not supported.
# MAGIC - **Multiple triggers (Beta):** up to five per job; any one starts a run (for example a table update trigger plus a backup schedule). Continuous cannot be combined with others.
# MAGIC - **One run at a time by default:** raise the maximum concurrent runs to allow more. With queueing disabled, runs from most trigger types are skipped when they would go over the limit.
# MAGIC
# MAGIC ## The checklist: choosing a trigger
# MAGIC 1. **What tells you the data is ready?** Files landing: file arrival. A table being updated: table update. Only a known, reliable time: a schedule.
# MAGIC 2. **Is the time fixed by the business?** A report due at 6:30 AM is time-based on purpose. Use a schedule, and make sure the data is ready before then.
# MAGIC 3. **Do files come in a batch?** Set **Wait after last change**; add **Minimum time between triggers** to cap how often the job runs.
# MAGIC 4. **Who writes the upstream table?** More than one job or person: trigger the downstream job on the table.
# MAGIC 5. **Is it safe to run twice?** Keep the load idempotent (Lesson A14): MERGE on a key, COPY INTO or Auto Loader.
# MAGIC 6. **Is it really always on?** Only a streaming workload that should never stop gets a continuous trigger.
# MAGIC
# MAGIC Memory trick: **Schedules guess. Data triggers know.**

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 14: `choose_trigger`, the checklist as a Jobs API trigger block
# MAGIC Plain Python. It does not call Databricks.

# COMMAND ----------

def choose_trigger(path=None, table=None,
                   ready_at=None, batch_wait_s=None,
                   always_on=False, tz="UTC",
                   when="ANY_UPDATED"):
    """Return a Jobs API trigger block.
    Data-driven first, the clock last."""
    if always_on:              # always-on streaming
        return {"continuous": {"pause_status": "UNPAUSED"}}
    if path:                   # files land in a volume
        fa = {"url": path}
        if batch_wait_s:       # wait for the whole batch
            fa["wait_after_last_change_seconds"] = \
                batch_wait_s
        return {"trigger": {"pause_status": "UNPAUSED",
                            "file_arrival": fa}}
    if table:                  # an upstream table commits
        names = ([table] if isinstance(table, str)
                 else list(table))
        return {"trigger": {"pause_status": "UNPAUSED",
                "table_update": {"table_names": names,
                                 "condition": when}}}
    if ready_at:               # reliably ready by HH:MM
        h, m = ready_at.split(":")
        cron = f"0 {int(m)} {int(h)} * * ?"
        return {"schedule": {
            "quartz_cron_expression": cron,
            "timezone_id": tz, "pause_status": "UNPAUSED"}}
    raise ValueError("Say how the data becomes ready")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 15: the two jobs, a 6:30 AM report, and no answer
# MAGIC Observed (local Python run): the schedule `0 30 6 * * ?` in UTC, `orders_ingest_job.json True`, `orders_gold_job.json True`, `Say how the data becomes ready`. Each block also parses with the Databricks SDK for Python `JobSettings` (field names only, not a run).

# COMMAND ----------

import json
ingest_t = choose_trigger(path=land, batch_wait_s=60)
gold_t = choose_trigger(table="workspace.silver.orders")
print(choose_trigger(ready_at="06:30")["schedule"])
for f, t in [("orders_ingest_job.json", ingest_t),
             ("orders_gold_job.json", gold_t)]:
    print(f, json.load(open(f))["trigger"] == t["trigger"])
try:
    choose_trigger()
except ValueError as e:
    print(e)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Build the real jobs (optional, Free Edition)
# MAGIC 1. Put `01_ingest_orders`, `02_silver_orders.sql` and `03_gold_daily_sales.sql` in `/Workspace/Shared/a15/` (or edit the paths in the two job files).
# MAGIC 2. Replace `WAREHOUSE_ID` with your SQL warehouse ID (Free Edition includes one 2X-Small serverless SQL warehouse) and `DASHBOARD_ID` with a published dashboard, or delete the `refresh_sales_dashboard` task.
# MAGIC 3. Run cells 1 to 8 first, so the landing folder and `workspace.silver.orders` exist. Then create the jobs from `orders_ingest_job.json` and `orders_gold_job.json` (Jobs API or the job's JSON editor), or in the Jobs UI with **Add trigger**.
# MAGIC 4. Drop a new file with a new name into the landing folder (cell 12 style). Expected: about a minute plus the 60-second wait later, `orders_ingest` starts; when `silver_orders` writes the table, `orders_gold` starts. Pause or delete both jobs before the cleanup cell.
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC The `orders_gold` job runs `gold_daily_sales` and then refreshes the sales dashboard. `workspace.silver.orders` is written by the file-triggered `orders_ingest` job, and sometimes by a manual backfill that a data engineer runs during the day. Gold must refresh after every change to `silver.orders`, and should not run when nothing changed. Which trigger should `orders_gold` use?
# MAGIC - A) A Scheduled trigger 30 minutes after the usual ingest time
# MAGIC - B) A file arrival trigger on `/Volumes/workspace/bronze/landing/orders/`
# MAGIC - C) A table update trigger on `workspace.silver.orders`
# MAGIC - D) A continuous trigger
# MAGIC
# MAGIC Answer: **C.** A table update trigger starts the job when the monitored table is updated, no matter which job or person wrote it, so both the nightly load and the backfill refresh gold, and nothing runs when the table did not change.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. A vendor drops 6 order files into the landing folder within about 20 seconds, once a night. You want one job run per night, not six. Which file arrival setting fits best?
# MAGIC 2. Every night the vendor overwrites `/Volumes/workspace/bronze/landing/orders/orders.csv` with a new file of the same name. The trigger, on a location without file events, never starts a run. Why?
# MAGIC 3. A table update trigger monitors `workspace.silver.orders` and `workspace.silver.customers`. The gold job should run only after both tables have been updated. What do you set?
# MAGIC
# MAGIC Solution: 1) **Wait after last change in seconds** set to 60: each new file resets the timer, so the run starts after the whole batch has landed. 2) Only new files trigger runs; overwriting a file with the same name does not, so use unique file names. 3) **Trigger when: All tables are updated** (`ALL_UPDATED`); Any table is updated would start a run after either one.

# COMMAND ----------

# MAGIC %md
# MAGIC Earlier lessons: A12 https://youtu.be/lCCwwExn9Gk · A13 Lakeflow Jobs tasks and dependencies (folder `a13-lakeflow-jobs-tasks-dependencies`) · A14 Jobs control flow (folder `a14-jobs-control-flow`)
# MAGIC
# MAGIC ## Optional cleanup
# MAGIC Pause or delete the two jobs first if you created them. Then this drops only the three schemas cell 1 created, with every table and volume inside them.

# COMMAND ----------

# for s in ["gold", "silver", "bronze"]:
#     spark.sql(f"DROP SCHEMA workspace.{s} CASCADE")
