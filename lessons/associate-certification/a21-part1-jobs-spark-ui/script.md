# A21 Part 1 Jobs + Spark UI — narration script

Databricks Data Engineer Associate exam prep, Lesson A21 Part 1. Exam guide Aug 2026, Section 6 Troubleshooting, Monitoring, and Optimization (10%).

## 01 hook
Exam question. Your nightly orders job usually takes twelve minutes. Last night it took twenty five. In the longest stage, a typical task takes six seconds, but the slowest task takes eleven minutes and reads most of the shuffle data. A teammate wants to double the workers. What should you do first?

## 02 welcome
Welcome to Build and Teach. Today we'll learn how to troubleshoot a slow Lakeflow job. You'll compare a run with its history, read the task graph, and find skew, shuffle, and spill in the Spark U I.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson twenty one, part one, of our Databricks Data Engineer Associate series. It covers section six, troubleshooting, monitoring, and optimization, ten percent of the exam. Part one covers three objectives. Compare runs with their history, monitor job health in the Lakeflow Jobs U I, and find skew, shuffling, and disk spill in the Spark U I stage metrics. Free Edition flag. Free Edition runs on serverless compute, and the Spark U I isn't available on serverless. You'll use the job run views and the query profile instead. I haven't run this live, so every result is expected from the docs, and the numbers are made up for teaching.

## 05 recap
In lesson twelve, we tuned joins and shuffle partitions. In lessons thirteen to fifteen, we built the nightly orders job. Today, that job got slow, and we find out why. Part two covers Liquid Clustering, predictive optimization, and common failures. The Foundations videos are linked in the description.

## 06 trap
Here's the exam trap. The wrong answer is add more workers, or use a bigger cluster, when the evidence points to one slow task. A stage finishes only when its last task finishes, so extra workers just sit idle. The second trap is jumping straight into the Spark U I. First, check the run history.

## 07 scenario
Here's the scenario. It's the nightly orders job from lessons thirteen to fifteen, with four tasks, ingest, silver, gold daily sales, and the dashboard refresh. It usually takes about twelve minutes. Last night, it took about twenty five. It runs on classic job compute, so the Spark U I is available. The gold task joins orders to customers, and totals sales by order date and region. Region is the customer's state, and it's new in this lesson.

## 08 history
Step one, compare the run with its history. Open Jobs and Pipelines, click the job, and open the Runs tab. In the matrix view, each column is a run. The bar height shows each run's total duration, and each task cell shows that task's duration and status when you hover over it. Databricks keeps run history for sixty days. In our job, the last seven runs took about twelve minutes. Last night's bar is twice as tall. Only one task grew, gold daily sales, from about five minutes to eighteen. That's the baseline comparison the exam asks about.

## 09 alerts
Two settings make slow runs visible without anyone checking by hand. Set an expected duration on the job, and the matrix view and runs list show a warning when a run takes longer. Then add a duration warning notification, so someone gets an email. For a baseline longer than sixty days, the system dot lakeflow tables hold run records, if you have access.

## 10 statuses
Step two, check the job's health. Databricks sets a run's final status from its leaf tasks, the tasks with nothing downstream. Succeeded means every task succeeded. Succeeded with failures means some task failed, but every leaf task succeeded. Failed means a leaf task failed. Skipped can mean the maximum concurrent runs was reached, and timed out means the run hit its timeout.

## 11 graph
Click a run's start time to open its details. The graph view shows the tasks as a directed acyclic graph, or D A G. If the dashboard didn't refresh, the graph shows which upstream task failed or is still running. Click a task to see its duration, status, and logs. The timeline view shows how long each task ran, and the list view sorts tasks by duration. Now hover over the run's duration. It splits into queued, waiting for resources, library installation, and running. Our extra time sits in running, so the problem is the work itself, not startup. Part two covers the other phases.

## 12 failrates
For failure rates across all jobs, open the Runs tab under Jobs and Pipelines. Filter to jobs, and you get a finished runs count graph of failed, skipped, and successful runs over the last forty eight hours, plus a table of the top five error types. If you're not an admin, filter run as to yourself to see the graph.

## 13 sparkui
Step three, open the Spark U I. From the task run, open the cluster that ran the gold task, and click Spark U I. Databricks suggests this order. First, the jobs timeline. Look for failed jobs, long gaps, or one long job. Then open the longest job, and sort its stages by duration. Note the input, the shuffle read and write, and the number of tasks. Then check that stage for skew or spill.

## 14 metrics
Step four, read the stage metrics. The stage page shows summary metrics for all its tasks, with minimum, twenty fifth percentile, median, seventy fifth percentile, and max columns. The rows that matter are duration, shuffle read, shuffle write, spill memory, spill disk, and peak execution memory.

## 15 skew
Databricks' rule of thumb is this. If the max duration is fifty percent or more above the seventy fifth percentile, the stage might have skew. Ours is more than a hundred times slower, and that one task read almost all of the shuffle data. That's skew.

## 16 shufflespill
A shuffle moves rows between executors, so all rows with the same key land in the same partition. Joins and group bys shuffle, so large shuffle numbers can be normal. Spill happens when Spark runs low on execution memory and writes data to disk. The stage shows spill only when it spilled. In our stage, only the skewed task spills, so fix the skew, and the spill goes with it.

## 17 hotkey
To confirm the key, count rows per customer. In the fictional data, one wholesale account, customer one thousand and one, placed most of last night's orders in a bulk import. All of its rows go to one shuffle partition, and one task does all that work.

## 18 fixes
Step five, fix the cause. First, check adaptive query execution, or A Q E. It's on by default, and it splits skewed partitions in sort merge and shuffle hash joins. Second, broadcast the small side, like in lesson twelve. Third, salt or pre aggregate the hot key. Fourth, for skew that comes from the table's layout, Databricks suggests Liquid Clustering. That's part two. A Q E treats a partition as skewed only when it's bigger than five times the median, and bigger than two hundred fifty six megabytes. Broadcast joins are never skew optimized. For spill without skew, set shuffle partitions to auto, process fewer rows or columns, or use workers with more memory. Change one thing, rerun the job, and compare with the baseline.

## 19 free
What can you practice in Free Edition? It's serverless only, so the Spark U I, its stage pages, and the summary metrics table need classic compute in a paid workspace. But the runs tab, the matrix view, the graph, timeline, and list views, rows read and written, performance insights, and the query profile all work on serverless, per the docs. Free Edition also allows at most five concurrent job tasks, which is plenty for our four tasks.

## 20 serverless
On serverless, open the job run's timeline view. Hover over the long task to see rows read and written, and expand it to see its queries. A lightbulb marks performance insights, including data skew and data spill. Then open the query profile. Its operator graph shows time spent, memory peak, and rows, and top operators lists the most expensive steps.

## 21 nb_data
Now the notebook. Cell one creates a practice schema and two hundred thousand fictional orders. Eighty percent of them belong to customer one thousand and one, so the data is skewed on purpose. Cell two creates a small customers table with a state for each customer, then counts rows per customer. Expected, customer one thousand and one comes first, with one hundred sixty thousand rows.

## 22 nb_gold
Cell three runs the gold aggregation, the join plus the group by, and writes the result. Then open the query profile from the link under the cell, and look at the top operators. Cell four broadcasts the small customers table, so the join doesn't shuffle the orders. The plan should show a broadcast hash join. Then it cleans up, and drops only what the notebook created.

## 23 checklist
Here's the practical takeaway, a six step checklist. One, is this run really slower than recent runs? Two, which task grew, and in which phase? Three, on serverless, compare rows read with a fast run. Four, in the Spark U I, find the longest job and its longest stage. Five, check for skew and spill. Six, fix one thing, and re-measure against the baseline.

## 24 examq
Here's an original exam style question. A Lakeflow job runs on serverless compute in Free Edition. One task gets slower every night. Where do you look for evidence of skew or spill? A, the Spark U I stages tab. B, the run's timeline view, the task's query metrics and insights, and the query profile. C, the compute event log. D, nowhere. Pause the video, and pick one.

## 25 examans
The answer is B. Serverless job runs show rows read and written, performance insights like data skew and data spill, and a query profile for each query. A is wrong, because the Spark U I needs classic compute. C is wrong, because serverless has no compute event logs. And D is wrong, because these metrics exist for serverless jobs.

## 26 challenge
Your practice challenge. Question one. A task in the middle of the graph fails, but every leaf task succeeds. What's the run's status? Question two. A typical task takes eight seconds, and the slowest takes nine minutes. What does that most likely show? Question three. A stage shows spill memory and spill disk. What happened? Pause the video, and write down your answers.

## 27 answer
Here's the explanation. Question one, succeeded with failures, because the status comes from the leaf tasks. Question two, data skew. The max is far more than fifty percent above the seventy fifth percentile. Question three, Spark ran low on execution memory, and wrote intermediate data to disk, which slows the stage.

## 28 answer_hook
Back to the opening question. The answer is B, treat it as data skew, and fix the skewed key. One oversized partition is still processed by one task, so doubling the workers just adds idle cores. A is the trap.

## 29 trick
Here's the memory trick. When, where, why. Run history tells you when it got slow, the task graph tells you where, and the stage metrics tell you why.

## 30 close
Let's recap. Start with run history, and compare with a baseline. A run's status comes from its leaf tasks. Skew is a max far above the seventy fifth percentile, and spill shows up as spill memory and spill disk. On serverless, use insights and the query profile. Next time, in part two, we fix the layout with Liquid Clustering, let predictive optimization do the maintenance, and triage startup, library, and memory failures. The notebook and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A twenty one part one folder. Thanks for watching Build and Teach.
