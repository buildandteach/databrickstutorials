# A21 Part 2 Liquid Clustering, predictive optimization and common failures

Lesson A21 Part 2 of the **Databricks Data Engineer Associate exam prep series**, the last lesson of the free Associate series: Liquid Clustering, `CLUSTER BY AUTO` and predictive optimization, then how to triage cluster startup failures, library conflicts and out-of-memory errors. For **Databricks Free Edition** (serverless), with classic-compute-only steps in a separate file.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 6, Troubleshooting, Monitoring, and Optimization (10%)**:

- Understand the features of Liquid Clustering and predictive optimization.
- Diagnose cluster startup failures, library conflicts, and out-of-memory issues.

Video coming soon.

Previous lesson: [A21 Part 1 Monitoring Lakeflow Jobs and the Spark UI](../a21-part1-jobs-spark-ui/).

## On the job

`gold.daily_sales` (one row per `order_date` and `region`) was partitioned by `order_date`, with a nightly `OPTIMIZE ... ZORDER BY (region)` job. The dashboard filters on both columns.

```sql
CREATE OR REPLACE TABLE gold.daily_sales
CLUSTER BY (order_date, region)
AS
SELECT o.order_date, c.state AS region,
       COUNT(*) AS orders, SUM(o.amount) AS sales
FROM silver.orders o
JOIN silver.customers c USING (customer_id)
GROUP BY o.order_date, c.state;
```

Then delete the ZORDER job and let predictive optimization run `OPTIMIZE`. Or use `CLUSTER BY AUTO` (Unity Catalog managed table, Runtime 15.4 LTS or above, predictive optimization enabled).

Memory trick: **Cluster, don't partition; let predictive optimization do the chores.** And: **collect kills the driver, skew kills the executor.**

## Liquid Clustering and predictive optimization

| Fact | Detail |
|---|---|
| Replaces | Partitioning and `ZORDER` (can't be combined with either) |
| Keys | Up to four, the columns most used in filters |
| Changing keys | `ALTER TABLE ... CLUSTER BY (...)`, no rewrite; then `OPTIMIZE ... FULL` once |
| Check / remove | `DESCRIBE DETAIL` (`clusteringColumns`) / `ALTER TABLE ... CLUSTER BY NONE` |
| Predictive optimization runs | `OPTIMIZE` (clustering + compaction, never `ZORDER`), `VACUUM` (7-day default), `ANALYZE` |
| Where | Unity Catalog **managed** tables only, on serverless jobs compute; inherits account > catalog > schema > table; Premium plan or above |
| Recommendation | Turn off your own scheduled `OPTIMIZE` jobs on tables it manages |

## Failure triage

| Run breakdown phase | Likely failure | First check |
|---|---|---|
| Waiting for resources | Startup | Termination code: `INIT_SCRIPT_FAILURE`, `GLOBAL_INIT_SCRIPT_FAILURE`, `SPARK_STARTUP_FAILURE`, capacity, quota. Serverless standard mode starts in about 4 to 6 minutes |
| Library installation | Library conflict | Preinstalled version in the runtime release notes, pin versions, `%pip` then `dbutils.library.restartPython()` |
| Running | Out of memory | Driver: `collect()`, `toPandas()`. Executor: skew, too few shuffle partitions, big broadcasts |

## Free Edition

Expected to work (per the docs, not run live): clustered managed tables, `CLUSTER BY AUTO`, `OPTIMIZE` and `OPTIMIZE ... FULL`, `DESCRIBE DETAIL`, the `collect()` versus `groupBy` rewrite, `%pip` and the Environment side pane. **Not confirmed:** whether predictive optimization is enabled on Free Edition (the docs require a Premium plan or above); the notebook shows how to check. Classic compute only: see [`paid_workspace_only.md`](paid_workspace_only.md).

## Files

| File | What it is |
|---|---|
| `layout_failures_a21_part2.ipynb` | The lesson notebook (authoritative) |
| `layout_failures_a21_part2.py` | Databricks source form of the same notebook |
| `paid_workspace_only.md` | Termination codes, cluster libraries and sizing on classic compute. Not run |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** behavior and outputs are expected from the Databricks docs (Liquid clustering, Automatic liquid clustering, Predictive optimization, Query performance insights, Diagnose Lakeflow Jobs performance, Classic compute termination error codes, Troubleshoot compute issues, Install libraries, Notebook-scoped Python libraries, Serverless dependencies, Spark memory issues, Skew and spill, Serverless compute limitations, Free Edition limitations; fetched Dec 7, 2026) and the Databricks Knowledge Base (driver out-of-memory messages).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
