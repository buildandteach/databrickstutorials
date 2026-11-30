# Lakeflow Jobs Retries: Orders Loaded Twice? Make the Task Idempotent (Jobs Control Flow)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A14, Jobs Control Flow: Retries, If/Else and For Each](../../lessons/associate-certification/a14-jobs-control-flow/) in the Databricks Data Engineer Associate Series. Exam guide Section 4, Working with Lakeflow Jobs.

A retry policy re-runs a failed Lakeflow Jobs task up to a set number of times (`max_retries` in the Jobs API). A retry re-runs the whole task from the start. Idempotent means running a task twice gives the same result as running it once, so only idempotent tasks are safe to retry.

A14 exam-style question: the nightly `ingest_orders` task runs `INSERT INTO bronze.orders` and has 2 retries. One night it fails in a later step, then succeeds on a retry, and last night's orders are in `bronze.orders` twice. What's the best fix? Answer: make the ingest idempotent and keep the retries. More retries make it worse, and removing them loses the protection from passing failures.

```sql
MERGE INTO bronze.orders AS t
USING new_orders AS s          -- tonight's order files
ON t.order_id = s.order_id
WHEN NOT MATCHED THEN INSERT *
```

Checklist before you add retries: idempotent retries (is the task safe to run twice?), a fail path (a notify task with Run if At least one failed), loop grain (one For each iteration per region, so one region can fail and retry alone).

Serverless jobs auto-optimize retries by default, so a task can be retried even with no retry policy ([Configure and edit tasks in Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/configure-task)). Free Edition is serverless only. For a task that must run at most once, uncheck **Enable serverless auto-optimization** in the Retry Policy dialog ([Run your Lakeflow Jobs with serverless compute](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)).

## Memory trick

Safe to rerun, safe to retry. If running it twice changes the result, don't retry it yet.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
