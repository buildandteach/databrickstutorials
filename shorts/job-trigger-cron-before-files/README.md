# Job Triggers: Cron Ran Before the Files Landed? Use a File Arrival Trigger (Lakeflow Jobs)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A15, Job Triggers: Scheduled, File Arrival and Table Update](../../lessons/associate-certification/a15-job-triggers/) in the Databricks Data Engineer Associate Series. Exam guide Section 4, Working with Lakeflow Jobs.

A trigger decides when a Lakeflow Jobs run starts. Scheduled triggers are time-based (a simple interval, or an advanced schedule in Quartz cron syntax). File arrival and table update triggers are data-driven: they start a run when new files land in a Unity Catalog volume or external location, or when a monitored table is updated. Continuous keeps the job always running.

A15 exam-style question: the vendor's `orders` files usually land around 1:30 AM, so the job is scheduled for 2:00 AM (`0 0 2 * * ?`). Some nights the files land at 2:40 AM. The run is green, but the dashboard is missing a day. What should you change? Answer: replace the schedule with a file arrival trigger on the landing folder. A schedule is a guess about when the data is ready, and moving it to 3 AM only moves the guess.

```json
{"trigger": {"pause_status": "UNPAUSED",
             "file_arrival": {
               "url": "/Volumes/workspace/bronze/landing/orders/",
               "wait_after_last_change_seconds": 60}}}
```

File arrival triggers check for new files about every minute (best effort). Only new files start runs: overwriting a file with the same name does not. **Wait after last change** turns a batch of files into one run ([Trigger jobs when new files arrive](https://docs.databricks.com/aws/en/jobs/file-arrival-triggers)).

Pick the trigger from what tells you the data is ready: files land = file arrival, a table is updated = table update ([Trigger jobs when source tables are updated](https://docs.databricks.com/aws/en/jobs/trigger-table-update)), a fixed business time = scheduled ([Run jobs on a schedule](https://docs.databricks.com/aws/en/jobs/scheduled)), an always-on stream = continuous ([Run jobs continuously](https://docs.databricks.com/aws/en/jobs/continuous)). A table update trigger on `workspace.silver.orders` refreshes gold after any write, even a manual backfill.

Free Edition: this works with a volume in the `workspace` catalog. The jobs limit is a maximum of 5 concurrent job tasks per account.

## Memory trick

Schedules guess. Data triggers know. If the data decides when it's ready, let the data start the job.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
