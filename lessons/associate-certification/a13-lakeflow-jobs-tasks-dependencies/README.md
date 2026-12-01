# A13 Lakeflow Jobs: tasks and dependencies

Lesson A13 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition**.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 4, Working with Lakeflow Jobs (16%)**:

- Configure common tasks (notebook, SQL query, dashboard, and pipeline tasks) and their dependencies using Lakeflow Jobs and its directed acyclic graph (DAG) task graph.

Video: [youtu.be/FGQ5pScb8XY](https://youtu.be/FGQ5pScb8XY)

Previous lessons: [A10 Gold layer views](../a10-gold-layer-views/), [A11 Data quality checks](../a11-data-quality-checks/), [A12 Spark tuning basics](../a12-spark-tuning-basics/).

## On the job

A nightly `orders` job runs four tasks in order: `ingest_orders` (Notebook) loads new orders into `bronze.orders`, `silver_orders` (SQL file) cleans them into `silver.orders`, `gold_daily_sales` (SQL file) totals them into `gold.daily_sales`, and `refresh_sales_dashboard` (Dashboard) refreshes the published sales dashboard. If `gold_daily_sales` depends only on `ingest_orders`, it can start at the same time as `silver_orders`, read `silver.orders` before it is rewritten, and leave a green run with stale gold. The fix is one dependency: `gold_daily_sales` depends on `silver_orders`.

Memory trick: **No line, no wait.** If there is no dependency line into a task, it does not wait.

## Sample data only

Six fictional practice orders (Nov 27 and Nov 28, 2026), inserted with SQL. No download and no personal data.

## Setup on Databricks Free Edition

1. Clone the repo into a **Git folder** (Workspace, Create, Git folder), or import this whole lesson folder. **Keep the notebook next to `02_silver_orders.sql`, `03_gold_daily_sales.sql` and `nightly_orders_job.json`**: cells 3 and 8 open them by relative path.
2. Open `lakeflow_jobs_tasks_dependencies_a13.ipynb` on **Serverless** and run all.

Cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). Then it creates those three new schemas, with `bronze.orders`, `silver.orders` and `gold.daily_sales` inside them. **When you are done, run the cleanup cell**: it drops the three schemas.

Free Edition works for this lesson: jobs run on serverless compute, and the included 2X-Small serverless SQL warehouse runs SQL and dashboard tasks. Free Edition jobs limit: **a maximum of 5 concurrent job tasks per account**. That limits tasks running at the same time (across all your jobs), not how many tasks a job can hold. Classic jobs compute and pro SQL warehouses are paid-plan options.

## Build the real job (optional)

1. Put `01_ingest_orders`, `02_silver_orders.sql` and `03_gold_daily_sales.sql` in `/Workspace/Shared/a13/` (or edit the paths in `nightly_orders_job.json`).
2. Replace `WAREHOUSE_ID` with your SQL warehouse ID. For the dashboard task, publish a dashboard on `gold.daily_sales` and replace `DASHBOARD_ID`, or delete that task.
3. Create the job from `nightly_orders_job.json` (Jobs API, or the job's JSON editor), or wire the same four tasks in the Jobs UI with **Depends on**.

## What a successful run should show

| Check | Result |
|---|---|
| Cell 3 (night one, right order) | `gold.daily_sales`: 2026-11-27, 2 orders, 55.50 |
| Cell 5 (gold first, on purpose) | no error, still only 2026-11-27 (stale gold) |
| Cell 6 (silver, then gold) | 2026-11-27 2 orders 55.50 and 2026-11-28 2 orders 52.00 |
| Cell 8 (`check_dag` on the job file) | broken: `['gold_daily_sales does not wait for silver_orders']`, fixed: `[]` |
| Cell 9 (fan-out) | `['6 tasks can start together (Free Edition runs 5 at once)']` |

Observed in a local Apache Spark 4.0.1 + open-source Delta Lake 4.0.0 run and a local Python run (not Databricks, and not a Lakeflow Jobs run). On Databricks, expect the same rows. Job behavior (Depends on, Run if, task types, limits) is from the Databricks docs, checked Nov 29, 2026.

## The checklist: before you save a job

1. **Task type.** Notebook, SQL (query, alert or `.sql` file), Dashboard (published dashboard), Pipeline (one Lakeflow pipeline update).
2. **Dependency.** Every task depends on the task that writes the table it reads. Gold reads silver, so gold depends on silver.
3. **Compute.** Notebook tasks on serverless; SQL and dashboard tasks on a serverless or pro SQL warehouse; pipeline tasks use the pipeline's settings.
4. **Task count.** On Free Edition, 5 or fewer tasks running at once (per account).
5. **Run if.** All succeeded (the default) on the main path; All done or At least one failed only for cleanup or alert tasks.

## Practice

1. Two tasks have no dependency path between them and their dependencies succeeded. What can happen? **They can run at the same time.**
2. Is the Free Edition limit 5 tasks in each job? **No. A maximum of 5 concurrent job tasks per account.**
3. Silver and gold are tables in one Lakeflow pipeline. How should the job run them? **One pipeline task; the pipeline orders silver before gold.**

Exam-style question: a `notify_on_failure` task depends on `silver_orders` and `gold_daily_sales` and should run only when at least one fails. Run if? **At least one failed** (not met: `Excluded`, skipped).

## Files

| File | What it is |
|---|---|
| `lakeflow_jobs_tasks_dependencies_a13.ipynb` | The lesson notebook (authoritative) |
| `lakeflow_jobs_tasks_dependencies_a13.py` | Databricks source form of the same notebook |
| `01_ingest_orders.py` | Task notebook for `ingest_orders` (inserts the night-two batch once) |
| `02_silver_orders.sql` | SQL file for `silver_orders` |
| `03_gold_daily_sales.sql` | SQL file for `gold_daily_sales` |
| `nightly_orders_job.json` | Jobs API JSON for the four-task job (placeholders for warehouse and dashboard IDs) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

The notebook, `.py` source and task notebook compile, the job JSON parses, and the PDF has 2 pages. Every notebook code cell (including cleanup) was run on local Apache Spark 4.0.1 with open-source Delta Lake 4.0.0 (not Databricks) with the `workspace` catalog steps skipped; outputs matched the table above. A Databricks Free Edition run and a Lakeflow Jobs run have not been recorded yet.

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
