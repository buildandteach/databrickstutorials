# A15 Job triggers: scheduled, file arrival and table update

Lesson A15 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition**.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 4, Working with Lakeflow Jobs (16%)**:

- Implement job schedules using Lakeflow Jobs with an understanding of trigger types (scheduled, file arrival, and table update).
- Choose between time-based and data-driven triggers based on data availability and pipeline dependencies.

Video: [youtu.be/S-lHh9yQoxY](https://youtu.be/S-lHh9yQoxY)

Previous lessons: [A13 Lakeflow Jobs tasks and dependencies](../a13-lakeflow-jobs-tasks-dependencies/), [A14 Jobs control flow](../a14-jobs-control-flow/). Companion Short: [job-trigger-cron-before-files](../../../shorts/job-trigger-cron-before-files/).

## On the job

A vendor drops the night's `orders` CSV files into `/Volumes/workspace/bronze/landing/orders/`, usually around 1:30 AM, so the job was scheduled for 2:00 AM. On late nights the 2:00 AM run finds no new files, loads nothing and ends green; the files land at 2:40 AM and wait until the next night. The fix splits the work into two jobs, each started by the data it needs:

```text
Job 1  orders_ingest   trigger: File arrival on /Volumes/workspace/bronze/landing/orders/
       ingest_orders --> silver_orders              (writes workspace.silver.orders)
Job 2  orders_gold     trigger: Table update on workspace.silver.orders
       gold_daily_sales --> refresh_sales_dashboard
```

The trap: **a schedule is a guess about when the data is ready**. Moving it to 3:00 AM only moves the guess.

Memory trick: **Schedules guess. Data triggers know.**

## Sample data only

Eleven fictional practice orders (Nov 29 to Dec 1, 2026) written as small CSV files into a new `bronze.landing` volume. No download and no personal data.

## Setup on Databricks Free Edition

1. Clone the repo into a **Git folder** (Workspace, Create, Git folder), or import this whole lesson folder. **Keep the notebook next to `02_silver_orders.sql`, `03_gold_daily_sales.sql`, `orders_ingest_job.json` and `orders_gold_job.json`**: cells 5, 8 and 15 open them by relative path.
2. Open `job_triggers_a15.ipynb` on **Serverless** and run all.

Cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). Then it creates those three new schemas, and the notebook creates the `bronze.landing` volume, `bronze.orders`, `silver.orders` and `gold.daily_sales` inside them. **When you are done, run the cleanup cell**: it drops the three schemas with everything inside.

Free Edition works for this lesson: the Free Edition limitations page lists a jobs limit of **5 concurrent job tasks per account** and does not list job triggers as unsupported (checked Dec 1, 2026). The file arrival trigger watches a volume in the `workspace` catalog. **Paid plans only:** external locations and file events need cloud storage you connect yourself (Free Edition does not support custom storage locations). So on Free Edition a file arrival trigger runs without file events (at most 50 such jobs per workspace, up to 10,000 files in the monitored path), and a table update trigger can monitor at most 10 tables.

## Build the real jobs (optional)

1. Put `01_ingest_orders`, `02_silver_orders.sql` and `03_gold_daily_sales.sql` in `/Workspace/Shared/a15/` (or edit the paths in the two job files).
2. Replace `WAREHOUSE_ID` with your SQL warehouse ID and `DASHBOARD_ID` with a published dashboard (or delete the `refresh_sales_dashboard` task).
3. Run notebook cells 1 to 8 first, so the landing folder and `workspace.silver.orders` exist. Then create the jobs from `orders_ingest_job.json` and `orders_gold_job.json` (Jobs API, or the job's JSON editor), or in the Jobs UI with **Add trigger**.
4. Drop a file with a **new name** into the landing folder. Expected: `orders_ingest` starts after about a minute plus the 60-second wait; when `silver_orders` writes the table, `orders_gold` starts. Pause or delete both jobs before the cleanup cell.

## What a successful notebook run should show

| Cell | Result |
|---|---|
| 5 (night one, file on time) | `4` |
| 6 (night two, the 2:00 AM run, vendor late) | `0`, no error (a job run would end green) |
| 8 (the run the late files would start) | `6`; gold `2026-11-29` 4 orders 107.50, `2026-11-30` 6 orders 120.00 |
| 10 (model of the file arrival timing rules) | `[60, 120]`, `[180]`, `[180, 1080]` |
| 11 (re-send a file with the same name) | `[]` |
| 12 (a file with a new name) | `['orders_2026-12-01_01.csv']`, then `1` |
| 13 (`DESCRIBE HISTORY silver.orders`) | versions 1 and 0, `CREATE OR REPLACE TABLE AS SELECT` |
| 15 (`choose_trigger`) | schedule `0 30 6 * * ?` UTC, `orders_ingest_job.json True`, `orders_gold_job.json True`, `Say how the data becomes ready` |

## Choosing a trigger (checklist)

1. **What tells you the data is ready?** Files landing: file arrival. A table being updated: table update. Only a known, reliable time: a schedule.
2. **Is the time fixed by the business?** A report due at 6:30 AM is time-based on purpose. Use a schedule, and make sure the data is ready before then.
3. **Do files come in a batch?** Set **Wait after last change**; add **Minimum time between triggers** to cap how often the job runs.
4. **Who writes the upstream table?** More than one job or person: trigger the downstream job on the table.
5. **Is it safe to run twice?** Keep the load idempotent (Lesson A14): MERGE on a key, COPY INTO or Auto Loader.
6. **Is it really always on?** Only a streaming workload that should never stop gets a continuous trigger.

## Practice

1. A vendor drops 6 order files within about 20 seconds, once a night. You want one run per night, not six. Which file arrival setting fits best? **Wait after last change in seconds = 60.**
2. The vendor overwrites `orders.csv` every night (same name, no file events), and no run starts. Why? **Only new files start runs; use unique file names.**
3. Gold must run only after both `workspace.silver.orders` and `workspace.silver.customers` are updated. What do you set? **Trigger when: All tables are updated (`ALL_UPDATED`).**

Exam-style question: `orders_gold` must refresh after every change to `workspace.silver.orders` (nightly load or a manual daytime backfill) and never when nothing changed. Which trigger? **A table update trigger on `workspace.silver.orders`.**

## Files

| File | What it is |
|---|---|
| `job_triggers_a15.ipynb` | The lesson notebook (authoritative) |
| `job_triggers_a15.py` | Databricks source form of the same notebook |
| `01_ingest_orders.py` | Task notebook for `ingest_orders` (MERGE on `order_id`, prints the new rows) |
| `02_silver_orders.sql` | SQL file for `silver_orders` (same as Lesson A13) |
| `03_gold_daily_sales.sql` | SQL file for `gold_daily_sales` (same as Lesson A13) |
| `orders_ingest_job.json` | Jobs API JSON for Job 1 (file arrival trigger, wait after last change 60 s; placeholder warehouse ID) |
| `orders_gold_job.json` | Jobs API JSON for Job 2 (table update trigger on `workspace.silver.orders`; placeholder warehouse and dashboard IDs) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

The notebook, `.py` source and task notebook compile, both job files parse and round-trip through the Databricks SDK for Python 0.171.0 `JobSettings` (field names only), and the PDF has 2 pages. Every notebook code cell (including cleanup) and the task notebook were run on local Apache Spark 4.0.1 with open-source Delta Lake 4.0.0 (not Databricks), with the `workspace` catalog, volume and `dbutils` steps replaced by local stand-ins and `read_files` replaced by an equivalent CSV read with the same schema string; outputs matched the table above. No trigger was evaluated: trigger behavior is from the Databricks docs (checked Dec 1, 2026). A Databricks Free Edition run and a Lakeflow Jobs run have not been recorded yet.

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
