# A21 Part 2 Liquid Clustering, predictive optimization, failures — narration script

Databricks Data Engineer Associate exam prep, Lesson A21 Part 2. Exam guide Aug 2026, Section 6 Troubleshooting, Monitoring, and Optimization (10%).

## 01 hook
Exam question. Your gold daily sales table is a managed table, partitioned by order date, with a nightly Z order job on region. Predictive optimization is enabled, and the dashboard filters on both order date and region. What layout does Databricks recommend?

## 02 welcome
Welcome to Build and Teach. Today we'll learn Liquid Clustering and predictive optimization, and how to triage the three common job failures, startup, libraries, and out of memory.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson twenty one, part two, the last two objectives of section six. Understand the features of Liquid Clustering and predictive optimization, and diagnose cluster startup failures, library conflicts, and out of memory issues. Free Edition flag. Clustered tables, optimize, and the memory fixes should work on serverless. Whether predictive optimization is on in Free Edition is unconfirmed, and init scripts and cluster libraries need classic compute. I haven't run this live, so results are expected from the docs.

## 05 recap
In part one, run history told us when the job got slow, the task graph told us where, and the stage metrics told us why. Today, we fix the gold table's layout, and then triage jobs that fail, not just run slowly. This is the last lesson of our free Associate series.

## 06 traps
Here are the four exam traps. One, still using Z order on a table that should use Liquid Clustering. Two, scheduling your own optimize jobs when predictive optimization already runs them. Three, expecting predictive optimization on external tables. And four, blaming the executors for a driver problem.

## 07 old
Here's the scenario. In part one, the gold task built daily sales by order date and region. The old layout has a partition per day, plus a nightly Z order job on region. That job has to be scheduled, paid for, and kept in sync with the dashboard's filters.

## 08 cluster
Step one, use Liquid Clustering instead. Add cluster by to the statement that builds the table. In a create table as select, cluster by goes right after the table name, not in the select. Here the keys are order date and region, the dashboard's filters.

## 09 features
What to know for the exam. Liquid Clustering replaces both partitioning and Z order, and you can't combine it with either. You can pick up to four clustering keys, the columns you filter on most. You can change the keys later without rewriting existing data. Optimize clusters incrementally, rewriting only data that needs it. And describe detail shows the keys.

## 10 existing
For an existing unpartitioned table, alter the table to cluster by your keys, then run optimize full once. Alter on its own doesn't recluster data written earlier, so the first optimize after enabling clustering, or changing keys, is full. Cluster by none stops future clustering without a rewrite. For a partitioned table, newer runtimes can convert it in place, but for a small gold table rebuilt every night, recreating it is simpler. Use the old partition and Z order columns as keys. Clustering helps most with high cardinality filters, heavy skew, fast growing tables, concurrent writes, and changing access patterns.

## 11 auto
Step two, or let Databricks choose the keys. Cluster by auto analyzes the table's query history, picks the keys, and changes them only when the savings outweigh the cost. It needs a Unity Catalog managed table, and predictive optimization enabled. One catch. A create or replace without cluster by auto turns it off, so keep the clause in your nightly statement.

## 12 po
Step three, predictive optimization. It finds Unity Catalog managed tables that need maintenance and runs it for you, and it's enabled by default. It runs optimize, which clusters and compacts small files, but never Z order. It runs vacuum, which deletes unreferenced files after a seven day window by default. And it runs analyze, which collects statistics.

## 13 pofacts
Facts the exam can test. It runs only on Unity Catalog managed tables, not on external tables, and not on tables shared to you. It runs on serverless jobs compute, so you don't schedule or size it. When it's on, Databricks recommends turning off your own scheduled optimize jobs. And it needs a Premium plan or above. It inherits from the account, to the catalog, to the schema, to the table, and you can override it at any level. Describe table extended shows whether it's on. To see what it did, check the table's history tab, or the predictive optimization operations history system table.

## 14 fix
So for our gold table, the full fix is this. Cluster by order date and region in the build statement, delete the nightly Z order job, and let predictive optimization run optimize.

## 15 phases
Step four, when the job fails instead of running slowly. Part one used the run breakdown, and failures line up with its phases. Waiting for resources points to startup. Library installation points to a library problem. And running points to the code, often out of memory.

## 16 startup
On classic compute, the cluster's event log shows a termination code. An init script failure means a cluster scoped init script couldn't load, or exited with an error. Remove it, restart to isolate it, then read its logs. A global init script failure needs an admin. Spark startup failure means the driver didn't start in time, so remove custom configs. And capacity or quota codes mean the cloud ran out, so try another instance type or zone, or raise the quota.

## 17 startup2
A long wait for resources on classic compute usually means slow machine launch, quota, or capacity. Instance pools, or several tasks sharing one job cluster, cut repeated startup time. Serverless has no init scripts and no event logs. There, a long wait usually means standard performance mode, with a typical startup of four to six minutes. Performance optimized mode starts faster.

## 18 libs
Library conflicts. The signs are a long library installation phase, a package marked failed on the cluster's libraries page, or an import error after you install something. Each runtime already ships many libraries, so check the preinstalled version in the release notes first. Then pin your versions. Percent pip installs a notebook scoped library, but it doesn't restart Python, so restart Python to load it. On serverless, there are no cluster libraries. Use percent pip, or the notebook's environment side pane. If a package breaks the environment, remove it, and use reset to defaults.

## 19 oom
Now out of memory. An analyst rewrites the orders aggregation as plain Python. Collect brings every row to the driver, a single machine. On a large table, the driver runs out of memory, and the Databricks knowledge base lists messages like, the spark driver has stopped unexpectedly and is restarting. Adding workers doesn't help. The fix is to keep the work in Spark. Group by order date, sum the amounts, and write the result as a table. The heavy work stays on the executors.

## 20 driverexec
Driver or executor? A driver out of memory error usually comes from collect or to pandas on a large DataFrame, or heavy Python on the driver. The driver stops and restarts. Aggregate first, or use a larger driver. An executor out of memory error comes from skew, too few shuffle partitions, or a large broadcast. Executors are lost, and the stage fails. Fix the skew, set shuffle partitions to auto, or add memory per core.

## 21 memcheck
To confirm an executor failure is really memory, Databricks suggests doubling the memory per core. If the job takes longer to fail, or doesn't fail, memory is the likely cause. On serverless, you can't set driver or executor memory, so the code fixes are what you have. Don't collect large results, fix the skew, and remove broadcast hints on large tables. Python user defined functions on serverless have a fixed one gigabyte memory limit.

## 22 free
What can you practice in Free Edition? Per the docs, clustered tables, cluster by auto, optimize and optimize full, describe detail, the collect versus group by rewrite, and percent pip. Not confirmed is whether predictive optimization is enabled there. Check it with describe table extended. If it's off, cluster by auto won't pick keys, and you run optimize yourself. Init scripts, event logs, cluster libraries, and sizing need classic compute.

## 23 nb_cluster
Now the notebook. Cell one creates a practice schema and a clustered daily sales table, with ten thousand fictional rows, clustered by order date and region. Cells two and three read the clustering columns with describe detail, change the keys, run optimize full, and show describe table extended, so you can read the predictive optimization row in your own workspace.

## 24 nb_mem
Cell four aggregates by region first, so collect brings back only five rows, which is safe. Collecting the whole table, or converting it to pandas, is the unsafe version on a big table. Then it cleans up, and drops only what the notebook created.

## 25 checklist
Here's the practical takeaway, a six step checklist. One, on a managed table, use cluster by, or cluster by auto. Two, no partitioning, and no Z order. Three, after new or changed keys, run optimize full once. Four, if predictive optimization is on, delete your own optimize jobs. Five, for a failure, find the phase, and read the termination code. Six, for out of memory, decide driver or executor.

## 26 examq
Here's an original exam style question. A notebook task converts the whole silver orders table to pandas, then groups by region. It fails, because the spark driver stopped unexpectedly and is restarting. The cluster has eight workers. What's the best fix? A, sixteen workers. B, aggregate in Spark first, and bring back only the small result. C, Z order by region. D, add an init script. Pause the video, and pick one.

## 27 examans
The answer is B. Converting to pandas pulls every row to the driver, so the driver runs out of memory. Aggregating in Spark keeps the heavy work on the executors, and only one row per region comes back. A adds workers, but the driver is the bottleneck. C changes the layout, not driver memory. And D has nothing to do with memory.

## 28 challenge
Your practice challenge. Question one. How many clustering keys can a table with Liquid Clustering have? Question two. You alter an existing table to cluster by new keys. What happens to the data that's already there? Question three. Predictive optimization is on. Does it maintain an external table? Pause the video, and write down your answers.

## 29 answer
Here's the explanation. Question one, up to four keys. Question two, nothing happens yet. Existing data isn't rewritten, so run optimize full to recluster it. Question three, no. Predictive optimization runs only on Unity Catalog managed tables.

## 30 answer_hook
Back to the opening question. The answer is D. Cluster by order date and region, and drop the Z order job. Liquid Clustering replaces both partitioning and Z order, and predictive optimization runs optimize for you, but never Z order. Cluster by auto works too.

## 31 trick
Here's the memory trick. Cluster, don't partition, and let predictive optimization do the chores. And for memory, collect kills the driver, and skew kills the executor.

## 32 close
Let's recap. Liquid Clustering uses up to four keys and replaces partitioning and Z order. Run optimize full after you add or change keys. Predictive optimization runs maintenance on managed tables only. And triage failures by phase, startup, library, or memory. That completes our free Associate series. Next, test yourself with the lesson twenty one quiz. The notebook and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A twenty one part two folder. Thanks for watching Build and Teach.
