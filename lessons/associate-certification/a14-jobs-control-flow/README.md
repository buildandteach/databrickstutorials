# A14 Jobs control flow: retries, If/else and For each

Lesson A14 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition**.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 4, Working with Lakeflow Jobs (16%)**:

- Implement control flows (retries and conditional tasks such as branching and looping) using Lakeflow Jobs for pipeline orchestration.

Video: [youtu.be/eKb-a1nbLZM](https://youtu.be/eKb-a1nbLZM)

Previous lessons: [A12 Spark tuning basics](../a12-spark-tuning-basics/), [A13 Lakeflow Jobs tasks and dependencies](../a13-lakeflow-jobs-tasks-dependencies/). Companion Short: [jobs-retry-not-idempotent](../../../shorts/jobs-retry-not-idempotent/).

## On the job

The nightly `orders` job from Lesson A13 grows up:

```text
ingest_orders (retries: 2)
  --> has_new_orders (If/else: new_rows > 0)
        true --> silver_orders --> gold_daily_sales
                   --> land_region_files (For each: TX, CO, OK)
notify_on_failure (Run if: At least one failed)
```

- **Retry the ingest twice**, but only after making it idempotent: `01_ingest_orders.py` uses a `MERGE` on `order_id`, so a retry adds nothing, and saves the number of new rows as the task value `new_rows`.
- **If new order files arrived, run silver and gold**: an If/else condition task checks `{{tasks.ingest_orders.values.new_rows}} > 0`, and `silver_orders` depends on its true outcome.
- **For each region, land a regional file**: a For each task over `["TX", "CO", "OK"]` (the customer states; the orders data has no store ID column) with concurrency 3 runs `04_land_region_file.py` once per region, passing `{{input}}` as `region`.
- **Fail path**: `notify_on_failure` runs only if at least one of ingest, silver, gold or the loop failed.

The trap: retrying a task that is not idempotent (an `INSERT INTO` that fails after its insert commits loads the same rows again on every retry), and hiding a branch or loop in notebook code instead of the job graph.

Memory trick: **Safe to rerun, safe to retry.** And branch and loop in the graph, not in the notebook.

## Sample data only

Four fictional practice orders (Nov 29, 2026) written as one CSV file into a new `bronze.landing` volume, and four fictional customers (TX, CO, OK, TX). No download and no personal data.

## Setup on Databricks Free Edition

1. Clone the repo into a **Git folder** (Workspace, Create, Git folder), or import this whole lesson folder. **Keep the notebook next to `02_silver_orders.sql`, `03_gold_daily_sales.sql` and `nightly_orders_job.json`**: cells 8 and 12 open them by relative path.
2. Open `jobs_control_flow_a14.ipynb` on **Serverless** and run all.

Cell 1 stops if a schema named `bronze`, `silver` or `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran earlier lessons, run their cleanup cells first). Then it creates those three new schemas, and the notebook creates the `bronze.landing` and `gold.exports` volumes, `bronze.orders`, `silver.customers`, `silver.orders` and `gold.daily_sales` inside them. **When you are done, run the cleanup cell**: it drops the three schemas with everything inside.

Free Edition works for this lesson, and nothing here needs a paid plan. Jobs run on serverless compute, and **serverless jobs auto-optimize retries by default**, so a task can be retried even without a retry policy (uncheck *Enable serverless auto-optimization* in the Retry Policy dialog for a task that must run at most once). Free Edition jobs limit: **a maximum of 5 concurrent job tasks per account**, so keep For each concurrency plus everything else running at 5 or fewer.

## Build the real job (optional)

1. Put `01_ingest_orders`, `02_silver_orders.sql`, `03_gold_daily_sales.sql`, `04_land_region_file` and `05_notify_on_failure` in `/Workspace/Shared/a14/` (or edit the paths in `nightly_orders_job.json`).
2. Replace `WAREHOUSE_ID` with your SQL warehouse ID.
3. Create the job from `nightly_orders_job.json` (Jobs API, or the job's JSON editor), or build the same tasks in the Jobs UI.
4. Run it twice: the second run's `has_new_orders` should be false (no new rows), so the true branch is skipped and `notify_on_failure` is Excluded.

## What a successful notebook run should show

| Cell | Result |
|---|---|
| 4 (INSERT INTO run three times, like 2 retries) | `rows 12, orders 4` |
| 6 (MERGE run twice) | `4 0`, `bronze.orders` 4 rows |
| 7 (model of the If/else comparison rules) | `False True`, then `True False` |
| 8 (silver, gold) | `2026-11-29`, 4 orders, 107.50 |
| 10 (regional files, TX landed twice) | TX 2 orders 60.00, CO 1 order 35.50, OK 1 order 12.00 |
| 12 (`check_control_flow`) | `[]`; `['ingest_orders retries but is not idempotent']`; `['land_region_files runs 8 iterations at once', 'no fail path: add a task that runs when something fails']` |

## Retry-and-branch checklist

1. **Idempotent retries.** If a task with retries runs twice, is the result the same? If not, fix it (MERGE on a key, COPY INTO, Auto Loader, overwrite one partition) or remove the retries. On serverless, also decide whether auto-optimization retries are acceptable.
2. **Branch in the graph.** Decisions go in an If/else condition task that reads a task value or job parameter. `==` and `!=` compare as strings; `>`, `>=`, `<`, `<=` compare as numbers.
3. **Fail path.** One task with Run if At least one failed (or All failed) that tells someone. It runs only after the retries are used up.
4. **Loop grain.** One For each iteration per independent unit, such as one region or one table, so it can fail and be retried alone. Downstream tasks depend on the For each task, not the nested task. Concurrency defaults to 1.
5. **Concurrency.** For each concurrency plus everything else running in the account stays at 5 or fewer on Free Edition.

## Practice

1. An If/else task checks `{{job.parameters.batch_size}} == 12` and the parameter is `12.0`. True or false? **False: `==` compares as strings.**
2. A For each task has no Concurrency set. How many iterations run at the same time? **One (default 1).**
3. `publish_exports` must wait for every iteration of `land_region_files`. What should it depend on? **The For each task `land_region_files`, not the nested task.**

Exam-style question: `ingest_orders` runs `INSERT INTO bronze.orders` with 2 retries, and some mornings last night's orders appear twice. Best fix? **Make the ingest idempotent (a MERGE on `order_id`) and keep the retries.**

## Files

| File | What it is |
|---|---|
| `jobs_control_flow_a14.ipynb` | The lesson notebook (authoritative) |
| `jobs_control_flow_a14.py` | Databricks source form of the same notebook |
| `01_ingest_orders.py` | Task notebook for `ingest_orders` (MERGE on `order_id`, task value `new_rows`) |
| `02_silver_orders.sql` | SQL file for `silver_orders` (same as Lesson A13) |
| `03_gold_daily_sales.sql` | SQL file for `gold_daily_sales` (same as Lesson A13) |
| `04_land_region_file.py` | Nested For each task notebook (one region per iteration) |
| `05_notify_on_failure.py` | Fail-path task notebook (Run if At least one failed) |
| `nightly_orders_job.json` | Jobs API JSON for the job (retries, If/else, For each, Run if; placeholder warehouse ID) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

The notebook, `.py` source and task notebooks compile, the job JSON parses, and the PDF has 2 pages. Every notebook code cell (including cleanup) and the two task notebooks were run on local Apache Spark 4.0.1 with open-source Delta Lake 4.0.0 (not Databricks), with the `workspace` catalog and volume steps replaced by local stand-ins and `read_files` replaced by an equivalent CSV read with the same schema string; outputs matched the table above. A Databricks Free Edition run and a Lakeflow Jobs run have not been recorded yet.

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
