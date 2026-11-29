# A13 Lakeflow Jobs: tasks and dependencies — narration script

Databricks Data Engineer Associate exam prep, Lesson A13. Exam guide Aug 2026, Section 4 Working with Lakeflow Jobs (16%).

## 01 hook
Exam question. A nightly job has three tasks. First, ingest orders. Then silver orders. Then gold daily sales. Silver and gold both depend only on ingest. Every run succeeds. But some mornings, the gold totals are missing last night's orders. What should you change?

## 02 welcome
Welcome to Build and Teach. Today we'll learn how to wire tasks together in Lakeflow Jobs, so that gold never runs before silver.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson thirteen of our Databricks Data Engineer Associate series. It covers one objective in section four, Working with Lakeflow Jobs, which is sixteen percent of the exam. Configure common tasks, meaning notebook, SQL query, dashboard, and pipeline tasks, and their dependencies, using Lakeflow Jobs and its task graph. Free Edition works for this lesson. It runs jobs on serverless compute, and it includes one two X small SQL warehouse for SQL and dashboard tasks. Its jobs limit is a maximum of five concurrent job tasks per account. Keep that word, concurrent, in mind. We'll come back to it.

## 05 recap
A quick recap. Lessons A seven to A eleven built bronze, silver and gold tables from our retail orders, and checked their quality. Last time, lesson A twelve tuned the Spark work. Today we schedule those steps as one nightly job, in the right order. If you're new to Databricks, the Foundations videos walk through the basics more slowly. They're linked in the description.

## 06 scenario
Here's the on the job version. Every night, a job should do four things in order. One, a notebook task called ingest orders loads new order files into bronze orders. Two, a SQL task called silver orders cleans bronze into silver orders. Three, a SQL task called gold daily sales totals silver into gold daily sales. And four, a dashboard task refreshes the published sales dashboard that reads gold. Notice the pattern. Each task reads the table that the task before it writes.

## 07 dag
Lakeflow Jobs draws your tasks as a directed acyclic graph, or dag. That's a set of tasks connected by one way arrows, with no loops. Each arrow is a dependency. The downstream task waits for the upstream task. Databricks runs upstream tasks before downstream tasks, and it runs as many tasks in parallel as it can. That last part is the trap. A task with no arrow into it from silver does not wait for silver.

## 08 types
The exam names four common task types. A notebook task runs a notebook, like our Python ingest step. On Free Edition it runs on serverless. Classic jobs compute is the other option, on paid plans. A SQL task runs a saved query, a SQL alert, or a SQL file, which can hold several statements. SQL tasks need a SQL warehouse. Serverless, or pro on paid plans. A dashboard task refreshes a published dashboard, and it can email a snapshot to subscribers. It also runs on a serverless or pro SQL warehouse. If you don't pick one, it uses the dashboard's default warehouse. And a pipeline task starts one update of an existing Lakeflow pipeline, optionally a full refresh. Its compute comes from the pipeline's own settings, because the pipeline definition owns its source code and compute.

## 09 details
A few details the exam likes. Databricks describes Lakeflow Jobs as a procedural way to define relationships between tasks, and Lakeflow pipelines as a declarative way to define relationships between datasets. Inside a pipeline, the pipeline works out which table feeds which. Between tasks in a job, you draw the arrows yourself. A dashboard task needs a published dashboard, and the person setting up the task needs at least can view on it. A pipeline runs one update at a time, so a job with a pipeline task is capped to a single concurrent run, even if max concurrent runs is higher. And the depends on field only shows up once a job has two or more tasks. If a task is selected in the graph when you add a new one, the new task depends on the selected one by default. That default is a common way to end up with gold depending on ingest, instead of silver.

## 10 sqlfiles
The two SQL files are short. The silver file rebuilds silver orders from bronze. It casts the order date to a date and the amount to a decimal, and it drops rows with no order i d or a negative amount. The gold file rebuilds gold daily sales from silver. It counts the orders and sums the sales for each order date. And here's the key line. Gold reads from silver orders. So gold has to wait for silver.

## 11 broken
Here's the broken graph. It looks reasonable, because gold does wait for something. After ingest orders succeeds, silver orders and gold daily sales both become ready, so Databricks can start them together. If gold reads silver orders before silver has rewritten it, gold totals yesterday's silver data. Both tasks succeed, the run is green, and the dashboard shows numbers that are missing last night's orders. Retries don't help, because nothing failed. A larger SQL warehouse doesn't help either, because the problem is order, not speed.

## 12 fixed
The fix is one dependency. Gold daily sales depends on silver orders. With the default run if condition, all succeeded, gold runs only after silver succeeds. In the Jobs U I, select the gold task, and open depends on. Remove the ingest task, add the silver task, and click save task.

## 13 json
In the Jobs A P I JSON, the same graph is a depends on list on each task. Every task has a task key. Ingest orders is a notebook task with a notebook path. It has no depends on list, so it's the root. Silver orders depends on ingest orders. It's a SQL task that runs a SQL file from the workspace, on a warehouse. Gold daily sales depends on silver orders. That one line is the fix. And refresh sales dashboard depends on gold, as a dashboard task with a dashboard i d and a warehouse i d. Those i ds are placeholders for your own. This file, nightly orders job dot JSON, is in the lesson folder.

## 14 pipeline
What if silver and gold were defined as tables in a Lakeflow pipeline instead? Then a single pipeline task replaces the two SQL tasks. Inside the pipeline, Databricks works out that silver feeds gold, and orders them itself. That's the jobs versus pipelines idea again. A job orders tasks. A pipeline orders datasets.

## 15 nb_setup
Now let's see the trap in a notebook. Cell one checks the schemas in the workspace catalog. If bronze, silver or gold already exists, it stops, so nothing of yours is touched. If you ran earlier lessons, run their cleanup cells first. Then it creates the three practice schemas. Cell two is night one. It creates bronze orders and inserts three fictional orders from November twenty seventh. One of them has no order i d, so silver will drop it.

## 16 nb_night1
Cell three reads the same two SQL files the job runs, then runs silver, then gold. Gold shows one day, the twenty seventh, with two orders and fifty five dollars fifty in sales. That's observed in a local Apache Spark run of this notebook, not on Databricks. On Databricks, expect the same rows.

## 17 nb_race
Cell four is night two. Three new orders land in bronze, for November twenty eighth. One has a negative amount, so silver will drop it. The ingest notebook in the lesson folder inserts this same batch when the job runs. Cell five shows what the broken graph allows. It isn't a job run. It just runs the statements in the bad order on purpose. Gold first, then silver. Both succeed. No error. But gold still shows only the twenty seventh. Last night's orders are missing. That's a green run with stale gold.

## 18 nb_fixed
In notebook cell six, we run them in the fixed order. Silver, then gold. Now gold has both days. The twenty eighth shows two orders and fifty two dollars in sales, because silver dropped the negative amount. Same data, same SQL. The only difference is the order.

## 19 answer_hook
So, back to the opening question. The answer is C. Make gold daily sales depend on silver orders. Tasks with no dependency between them can run at the same time, so gold can read silver orders before silver has finished updating it. A is wrong, because retries only rerun failed tasks, and nothing failed. B is wrong, because the problem is order, not speed. And D is wrong, because run if only decides whether a task runs once its dependencies finish. Gold still doesn't depend on silver, so it can still start with silver.

## 20 trick
Here's the memory trick. No line, no wait. If there's no dependency line into a task, it doesn't wait.

## 21 runif
Depends on sets the order. Run if sets the condition. All succeeded is the default. The task runs only if every dependency succeeded. Otherwise it's marked upstream failed. At least one succeeded, and none failed, are also marked upstream failed when they aren't met. All done runs after every dependency finishes, whatever the result, which is good for cleanup. At least one failed, and all failed, are for failure handling. When they aren't met, the task is marked excluded, and skipped. With the default, a failed silver task stops gold and the dashboard refresh. That's what you want. No refresh is better than a wrong one.

## 22 checklist
Before you save a job, run this checklist. One, the task type. Notebook for Python ingest, SQL for queries and SQL files, dashboard for a published dashboard refresh, and pipeline for a Lakeflow pipeline update. Two, the dependency. For every task, name the table it reads, and make the task that writes that table one of its dependencies. Gold reads silver, so gold depends on silver. Three, the compute. Notebook tasks on serverless, or jobs compute on paid plans. SQL and dashboard tasks on a serverless or pro SQL warehouse. Pipeline tasks use the pipeline's settings. Four, the task count. Count how many tasks can run at the same time. On Free Edition, keep it at five or fewer. And five, run if. Leave all succeeded on the main path. Use all done, or at least one failed, only for cleanup or alert tasks.

## 23 checkdag
Here's the reusable snippet. It checks a job's task list before you save it. It's plain Python, and it doesn't call Databricks. The first part reads the task keys and each task's depends on list, and it flags any dependency on a task that doesn't exist. The second part gives every task a level. A root task is level one, and every other task sits one level below its deepest dependency. If it walks into a task that's already on its path, that's a loop, and it raises a cycle error, because a job graph can't have loops. The third part counts the tasks at the same level, because those are the ones that can start together. If that's more than five, it warns you about the Free Edition limit. Treat that count as a quick warning, not an exact measure. The last part checks the rules you pass in. Must wait says, for example, gold daily sales must wait for silver orders. Upstream follows every dependency path back to the root. If silver isn't on one of gold's paths, you get a problem.

## 24 dag_run
In notebook cell eight, we load the job JSON from the lesson folder, and make a broken copy where gold depends on ingest. Then we check both, with the rule that gold must wait for silver. Here's what we observed. The broken list returns one problem. Gold daily sales does not wait for silver orders. The fixed list returns an empty list. That's from a local Python run of this notebook, not on Databricks.

## 25 free
Now the Free Edition limit, which the exam plan likes to call a five task cap. The Databricks Free Edition limitations page says a maximum of five concurrent job tasks per account. Concurrent means running at the same time. Per account means other jobs running at the same time count too. The docs don't say a job may only have five tasks. Databricks documents a general limit of one thousand tasks per job. A straight chain like our nightly job only ever runs one task at a time, so it's well under the limit. The limit matters when you fan out. Notebook cell nine builds one ingest task and six regional loads that all depend only on ingest. Check dag warns that six tasks can start together. To stay under five, chain some of them, or use a for each task with a concurrency of five or less. Control flow is the next lesson.

## 26 examq
Now an exam style question, one I wrote myself. A data engineer adds a notify on failure task to the nightly orders job. It depends on silver orders and gold daily sales, and it should run only when at least one of them fails. On a good night, it should not run. Which run if condition should the engineer choose? A. All succeeded. B. All done. C. At least one failed. D. None failed. Pause the video if you'd like to think.

## 27 examans
The answer is C. At least one failed runs the task when any of its dependencies failed. When nothing failed, the condition isn't met, so the task is marked excluded, and skipped. A is the default, and it would run the alert only on good nights, the opposite of what's needed. B runs after every dependency finishes, whatever the result, so it would alert every night. And D runs only when none of the dependencies failed.

## 28 snippet
Here's the practical takeaway, a dag review card. Before you save a job, write a line for each task. The task, its type, the table it reads, and what it depends on. Then check one rule. If a task reads a table, it depends on the task that writes that table. If you add the alert task, it depends on silver and gold, with run if set to at least one failed. Everything else stays on all succeeded. This card is on the cheat sheet.

## 29 challenge
Your practice challenge. Question one. Two tasks have no dependency path between them, and the tasks they depend on have succeeded. What can happen? Question two. On Free Edition, is the limit five tasks in each job? What exactly does it limit? Question three. Silver and gold are defined as tables in one Lakeflow pipeline. How should the nightly job run them? Pause the video and write down your three answers.

## 30 answer
Here's the explanation. Question one. They can run at the same time. Databricks runs as many tasks in parallel as it can, and only a dependency makes one task wait for another. Question two. No. Free Edition allows a maximum of five concurrent job tasks per account. That's how many tasks run at once, across all your jobs. It is not the number of tasks in one job. Question three. Add one pipeline task for the pipeline. A pipeline task starts a pipeline update, and inside the pipeline, Databricks works out that silver comes before gold.

## 31 close
Let's recap. The exam's four common task types are notebook, SQL, dashboard, and pipeline. Depends on sets the order, and tasks with no dependency path between them can run at the same time. If gold reads silver, gold must depend on silver. A missing dependency gives a green run with stale gold, and retries or a bigger warehouse don't fix it. All succeeded is the default run if condition. And Free Edition allows five concurrent job tasks per account, which limits how many run at once, not how many a job can hold. Here's the memory trick again. No line, no wait. Next time, in lesson fourteen, we cover jobs control flow. Retries, if else, and for each. The notebook, the job files and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A thirteen folder. Thanks for watching Build and Teach.
