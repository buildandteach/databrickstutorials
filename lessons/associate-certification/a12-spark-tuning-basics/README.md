# A12 Spark tuning basics: shuffle partitions, memory, broadcast threshold, re-measure

Lesson A12 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition**.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 3, Data Transformation and Modeling (22%)**:

- Understand the basic tuning parameters (`spark.sql.shuffle.partitions`, `spark.default.parallelism`, `spark.executor.memory` and `spark.driver.memory`, `spark.sql.autoBroadcastJoinThreshold`) and re-measure the performance.

Video: [youtu.be/lCCwwExn9Gk](https://youtu.be/lCCwwExn9Gk)

Previous lessons: [A08 Joins and unions](../a08-joins-unions/), [A09 Deduplication and aggregates](../a09-dedup-aggregates/), [A10 Gold layer views](../a10-gold-layer-views/), [A11 Data quality checks](../a11-data-quality-checks/).

## On the job

The daily report joins 5,000,000 orders (`silver.orders_big`) to 100,000 customers (`silver.customers_big`) and totals orders and sales by state (TX, CO, OK, NM). After a shared config change set `spark.sql.autoBroadcastJoinThreshold` to `-1`, the plan shows a `SortMergeJoin` that shuffles both sides, and the report got slower. Find the cause, change one setting, and re-measure.

## Sample data only

Fictional data generated with `spark.range`: 100,000 customers (25,000 per state) and 5,000,000 practice orders dated Nov 1 to Nov 28, 2026. No download and no personal data.

## What the notebook writes

Cell 1 stops if a schema named `silver` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran A11, run its cleanup cell first). Then it creates the new schema `workspace.silver` with two tables, `silver.customers_big` and `silver.orders_big`. Cell 7 (classic compute only) and the cleanup cell are commented out. **When you are done, run the cleanup cell**: it drops the schema.

## Setup on Databricks Free Edition

1. Home **New**, then **Notebook**, select **Python** and **Serverless**, or import `spark_tuning_basics_a12.ipynb`.
2. Run all. Cell 10 is a SQL cell.

Free Edition is partial for this lesson. Serverless notebooks allow only a few Spark properties, and `spark.sql.shuffle.partitions` is the only one of the four exam settings among them. `spark.sql.autoBroadcastJoinThreshold`, `spark.default.parallelism` and executor or driver memory need **classic compute (paid)**, so cell 7 is commented out. A broadcast hint (`F.broadcast` or `/*+ BROADCAST(c) */`) works on serverless. Serverless has no Spark UI; use the query profile.

`spark_tuning_basics_a12.py` is the Databricks source form. The `.ipynb` is authoritative. `cheatsheet.pdf` is the two-page cheat sheet (spec `cheatsheet-spec.json`), and `script.md` is the lesson narration.

## What a successful run should show

| Check | Result |
|---|---|
| Cell 5 (plan) | Free Edition: probably `BroadcastHashJoin` already (default threshold plus Adaptive Query Execution (AQE)) |
| Cell 7 (classic only) | observed locally: threshold -1 `SortMergeJoin` 1.46 s · 10 MB `BroadcastHashJoin` 0.67 s · shuffle partitions 8 0.55 s |
| Cells 8-9 | your own before/after medians; the hint plan shows `BroadcastHashJoin` (observed locally 0.67 s with the threshold still -1) |
| Cell 10 (SQL) | 4 rows: CO, NM, OK, TX with 1,250,000 orders each |

Timings above are from a local Apache Spark 4.0.1 run (local mode, 4 cores), not Databricks. Your numbers will differ: measure your own.

## The checklist: change one setting, then re-measure

1. **Baseline.** Several runs, keep the median; note join type, shuffle and spill.
2. **One suspect** from the evidence.
3. **Change one setting.** Only one.
4. **Re-run** the same query, data and compute, the same number of times.
5. **Compare.** Keep it only if faster and the results are identical.
6. **Write it down:** setting, old, new, before, after.

Memory trick: **One knob at a time. Then measure again.**

## Practice

1. Threshold `-1`: what does it do, and which join shows up? **Automatic broadcast joins are off; `SortMergeJoin`, both sides shuffled** (observed 1.46 s locally).
2. On Free Edition, which of the four settings can you set, and how do you still get a broadcast? **Only `spark.sql.shuffle.partitions`; use a broadcast hint.**
3. Run 3 used 8 shuffle partitions (0.67 s to 0.55 s). Use 8 everywhere in production? **No.** 8 fit 4 local cores and a 4-row result; measure on your own data and compute.

## Cheat sheet

[cheatsheet.pdf](cheatsheet.pdf) is the two-page lesson reference. `cheatsheet-spec.json` is its content spec.

## Files

| File | What it is |
|---|---|
| `spark_tuning_basics_a12.ipynb` | The notebook (authoritative) |
| `spark_tuning_basics_a12.py` | Databricks source form of the same notebook |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

The notebook and `.py` source compile, and the PDF has 2 pages. Every code cell was run on local Apache Spark 4.0.1 with open-source Delta Lake 4.0.0 (not Databricks) with the `workspace` catalog steps skipped and cell 7 uncommented; timings vary run to run, plans and the 4-row result matched. Serverless limits and AQE defaults are from the Databricks docs. A Databricks Free Edition run has not been recorded yet.

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
