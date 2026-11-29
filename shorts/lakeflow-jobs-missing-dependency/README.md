# Lakeflow Jobs: Gold Ran Before Silver? Add the Dependency (Tasks and Dependencies)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A13, Lakeflow Jobs: Tasks and Dependencies](../../lessons/associate-certification/a13-lakeflow-jobs-tasks-dependencies/) in the Databricks Data Engineer Associate Series. Exam guide Section 4, Working with Lakeflow Jobs.

In Lakeflow Jobs, each task's **Depends on** list (`depends_on` in the Jobs API) draws a line in the job's task graph. A task waits only for the tasks it depends on. Databricks runs upstream tasks first and runs as many tasks in parallel as it can, so tasks with no dependency between them can run at the same time.

A13 exam-style question: a nightly job has `ingest_orders`, `silver_orders` and `gold_daily_sales`. Silver and gold both depend only on `ingest_orders`. Every run succeeds, but some mornings gold is missing last night's orders. What should you change? Answer: make `gold_daily_sales` depend on `silver_orders`. Retries don't help (nothing failed), and a bigger SQL warehouse doesn't help (the problem is order, not speed).

```json
{"task_key": "gold_daily_sales",
 "depends_on": [{"task_key": "silver_orders"}],
 "sql_task": {"file": {"path": "/Workspace/Shared/a13/03_gold_daily_sales.sql"},
              "warehouse_id": "WAREHOUSE_ID"}}
```

Fixed graph: `ingest_orders` -> `silver_orders` -> `gold_daily_sales` -> `refresh_sales_dashboard`. The default Run if condition, All succeeded, means gold runs only after silver succeeds.

Checklist before you save a job: task type (Notebook, SQL, Dashboard, Pipeline), dependency (if a task reads silver, it depends on silver), compute (SQL and Dashboard tasks need a serverless or pro SQL warehouse), task count (how many run at the same time).

Free Edition: a maximum of 5 concurrent job tasks per account ([Databricks Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)). That is not a limit of 5 tasks per job. A straight chain runs one task at a time.

## Memory trick

No line, no wait. If there is no dependency line into a task, it does not wait.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
