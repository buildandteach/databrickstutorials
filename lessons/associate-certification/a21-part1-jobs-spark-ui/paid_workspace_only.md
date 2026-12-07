# Paid workspace only: the Spark UI on classic compute

Not available in Databricks Free Edition or on any serverless compute (the Databricks docs list the Spark UI as not available on serverless; use the query profile). Not run for this lesson. Steps from the Databricks Spark UI guide (fetched Dec 7, 2026).

1. Open the task run of `gold_daily_sales` > the cluster that ran it > **Spark UI**.
2. **Jobs timeline**: look for failed jobs or removed executors (red), gaps of a minute or more, one long job, or many small jobs.
3. Open the longest job, sort its **stages** by duration, note **Input**, **Output**, **Shuffle Read**, **Shuffle Write** and the number of tasks.
4. On the stage page, **Summary Metrics** (Min, 25th percentile, Median, 75th percentile, Max):
   - **Duration**: Max 50% or more above the 75th percentile = possible skew.
   - **Shuffle Read Size / Records**: one task reading most of the data = the hot key.
   - **Spill (Memory)** and **Spill (Disk)**: shown only when the stage spilled.
   - **Peak Execution Memory**.
5. No skew or spill? Check whether the stage is input/output bound.

Example (fictional numbers): 200 tasks; 75th percentile 6 s, Max 11 min; Shuffle Read 30 MB vs 2.8 GB; Spill (Disk) 0 vs 4.1 GB. That is skew; fix the key, not the cluster size.
