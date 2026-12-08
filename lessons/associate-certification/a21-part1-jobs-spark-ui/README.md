# A21 Part 1 Monitoring Lakeflow Jobs and the Spark UI

Lesson A21 Part 1 of the **Databricks Data Engineer Associate exam prep series**: troubleshoot a slow Lakeflow job. Compare a run with its history, read job statuses and the task graph, then find data skew, shuffle and disk spill in the Spark UI stage metrics. For **Databricks Free Edition** (serverless), with the classic-compute-only Spark UI steps in a separate file.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 6, Troubleshooting, Monitoring, and Optimization (10%)**:

- Identify trends in job performance using the Lakeflow Jobs run history view to compare current execution times against historical baselines.
- Use the Lakeflow Jobs UI to monitor pipeline health by interpreting job statuses, viewing directed acyclic graph (DAG) task graphs to spot upstream blockers, and tracking pipeline run times and failure rates.
- Identify common performance bottlenecks such as data skew, shuffling, and disk spilling by interpreting stage-level metrics in the Spark UI.

Video coming soon.

Previous lesson: [A20 Part 2 Declarative Automation Bundles and the Databricks CLI](../a20-part2-bundles-cli/). Next: [A21 Part 2 Liquid Clustering, predictive optimization and common failures](../a21-part2-layout-failures/).

## On the job

The nightly `orders_nightly` job from Lessons A13 to A15 (`ingest_orders`, `silver_orders`, `gold_daily_sales`, `refresh_sales_dashboard`) usually takes about 12 minutes. Last night it took about 25 (fictional numbers).

1. **When:** Jobs & Pipelines > the job > **Runs** tab > matrix view. Only `gold_daily_sales` grew (5 to 18 minutes). Run history is kept for 60 days. Set an expected duration and a **Duration Warning** notification.
2. **Where:** open the run. **Graph** (the DAG), **Timeline**, **List**. Hover over **Duration**: the extra time is in **Running**, not Queued, Waiting for resources or Library installation.
3. **Why:** Spark UI (classic compute) > jobs timeline > longest job > longest stage > **Summary Metrics**. Max duration far above the 75th percentile, one task reading most of the shuffle data and spilling to disk: skew on one hot `customer_id`.
4. Fix one thing (adaptive query execution, a broadcast join, salting or pre-aggregation, or Liquid Clustering in Part 2) and re-measure against the baseline.

Memory trick: **When, where, why.** Run history tells you *when*, the task graph tells you *where*, the stage metrics tell you *why*.

## Run status comes from the leaf tasks

| Status | Meaning |
|---|---|
| Succeeded | All tasks succeeded |
| Succeeded with failures | Some tasks failed, but all leaf tasks succeeded |
| Failed | One or more leaf tasks failed |
| Skipped | The run was skipped, for example because the maximum concurrent runs was reached |
| Timed Out | The run hit its timeout |
| Canceled | The run was canceled |

## Skew, shuffle and spill (stage Summary Metrics)

| Metric | What it tells you |
|---|---|
| Duration | Compare Max with the 75th percentile: 50% or more above it = possible skew |
| Shuffle Read / Shuffle Write | Data each task read or wrote for the next stage |
| Spill (Memory) / Spill (Disk) | Spark ran low on execution memory and wrote data to disk (shown only if the stage spilled) |
| Peak Execution Memory | Most memory used by shuffles, aggregations and joins |

## Free Edition

Free Edition is serverless only, and the Spark UI is **not available on serverless compute**. Expected to work (per the docs, not run live): the Runs tab and matrix view, Graph/Timeline/List, the run breakdown, query metrics (rows read and written), performance insights such as `DATA_SKEW` and `DATA_SPILL`, and the query profile. Not confirmed: which insights appear for this notebook's query; access to `system.lakeflow`. Classic compute only: see [`paid_workspace_only.md`](paid_workspace_only.md).

## Files

| File | What it is |
|---|---|
| `jobs_spark_ui_a21_part1.ipynb` | The lesson notebook (authoritative) |
| `jobs_spark_ui_a21_part1.py` | Databricks source form of the same notebook |
| `paid_workspace_only.md` | The Spark UI steps on classic compute. Not run |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** behavior and outputs are expected from the Databricks docs (Monitoring and observability for Lakeflow Jobs, Diagnose Lakeflow Jobs performance, Add notifications on a job, the Spark UI diagnosis guide, Query profile, Query performance insights, Serverless compute limitations, Free Edition limitations; fetched Dec 7, 2026). Run times and Spark UI numbers are fictional.

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
