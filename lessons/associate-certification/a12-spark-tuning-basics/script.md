# A12 Spark tuning basics: shuffle partitions, memory, broadcast threshold, re-measure — narration script

Databricks Data Engineer Associate exam prep, Lesson A12. Exam guide Aug 2026, Section 3 Data Transformation and Modeling (22%).

## 01 hook
Exam question. A join of orders to customers got slow. The plan shows a sort merge join that shuffles both tables, even though the customers table is small. Last month, a teammate set the auto broadcast join threshold to minus one. What should you change?

## 02 welcome
Welcome to Build and Teach. Today we'll learn the four Spark tuning settings on the exam, and the habit that matters even more. Change one setting, then measure again.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson twelve of our Databricks Data Engineer Associate series. It covers one objective in section three, Data Transformation and Modeling, which is twenty-two percent of the exam. Understand the basic tuning parameters, and re-measure the performance. The four parameters are shuffle partitions, default parallelism, executor and driver memory, and the auto broadcast join threshold. A heads up about Free Edition. It only runs serverless compute, and serverless lets you set very few Spark properties. So Free Edition is partial for this lesson. I'll say which parts need classic compute, which is a paid feature. The timings you'll see come from a local Apache Spark run on a four core laptop, not from Databricks. On screen, that's marked observed. Results from the Databricks docs are marked expected.

## 05 recap
A quick recap. Lesson A eight joined orders to customers. Lessons A nine and A ten aggregated them into gold. And last time, lesson A eleven guarded silver with data quality checks. Today we keep the same retail data, scaled up, and make the orders join fast. And then we prove it got faster. If you're new to Spark, the Foundations videos walk through the basics more slowly. They're linked in the description.

## 06 scenario
Here's the on the job version. A daily report joins five million orders to one hundred thousand customers, and totals orders and sales by state. Texas, Colorado, Oklahoma and New Mexico. After a shared config change, the report got slower, and the analyst wants to know why. The plan shows a sort merge join. Our job is to find the cause, fix one thing, and measure the result.

## 07 settings
Let's meet the four settings. Shuffle partitions sets how many partitions Spark uses after a shuffle, for DataFrame and SQL joins and aggregations. The open source default is two hundred. On Databricks serverless, the default is auto. Default parallelism is the R D D setting. It's the default number of partitions for R D D operations, like parallelize, reduce by key, or an R D D join. By default it's the total number of cores on the executors, and at least two. Next, executor memory and driver memory set how much memory each executor process and the driver get. In open source Spark, the default is one gigabyte each, and they're set when the compute starts. The auto broadcast join threshold is the largest table size, in bytes, that Spark will copy to every worker in a join. The default is ten megabytes. Minus one turns automatic broadcasting off.

## 08 shuffle_vs
The exam likes this detail. A DataFrame or SQL join uses shuffle partitions. Default parallelism is for R D Ds, so changing it does nothing for a DataFrame join. And the number matters both ways. Two hundred partitions for a small aggregate means lots of tiny tasks, each with scheduling overhead. Too few means huge partitions that can spill to disk. Adaptive Query Execution, or A Q E, helps here. It's on by default in Databricks, and it coalesces small partitions after a shuffle, at runtime. And on Databricks, setting shuffle partitions to auto turns on auto optimized shuffle.

## 09 memory
Memory is different. You set executor and driver memory when the compute starts. In open source Spark, that's a flag when you launch the job. On Databricks classic compute, which is a paid feature, it mostly comes from the node type you pick, plus the Spark config of the compute. Calling spark conf set inside a running notebook is too late, because the driver J V M is already running. And on serverless, Databricks sizes the compute for you.

## 10 broadcast
Now the broadcast threshold, the star of today's question. If one side of a join is smaller than the threshold, Spark copies it to every worker. That's a broadcast hash join, and the big side never has to shuffle. With the threshold at minus one, broadcasting is off. Spark falls back to a sort merge join, so it shuffles and sorts both sides. On Databricks, A Q E can also switch a sort merge join to a broadcast join at runtime, when one side turns out to be small. Its own threshold defaults to thirty megabytes. But don't push the main threshold too high. A big table copied to every worker can run out of memory.

## 11 setup
Let's build it. Create a Python notebook on serverless. Cell one checks the schemas in the workspace catalog. If silver already exists, it stops, so nothing of yours is touched. If you ran lesson eleven, run its cleanup cell first. Then cell one creates the new silver schema.

## 12 tables
Cell two makes the customers. Spark range gives one hundred thousand rows, and each one becomes a customer, with an i d from one hundred thousand and one up, a name, and a state. The states rotate, so there are twenty-five thousand customers in each of the four states. Cell three makes five million practice orders, the same way. Each order gets a customer i d, a date from the first of November to the twenty-eighth, and an amount. It's fictional data, but it's big enough that a tuning change actually shows up.

## 13 query
In notebook cell four, we have the daily report, wrapped in a function. It joins orders to customers on customer i d, groups by state, and counts the orders and sums the sales. A function means every run builds exactly the same query, which is what a fair measurement needs. Next, notebook cell five reads the plan, before we touch anything. Call explain, and look for the join in the physical plan. Sort merge join means both sides get shuffled. Broadcast hash join means the small side is copied. And every exchange in the plan is a shuffle. In our slow report, the plan shows a sort merge join, with an exchange on both sides.

## 14 checklist
Before changing anything, here's the checklist. One, measure the baseline. Run the query several times and keep the median, so one slow run doesn't fool you. Note the join type in the plan, and the shuffle and spill numbers. Two, name one suspect, using the evidence. Here, a small table is being shuffled instead of broadcast. Three, change one setting. Only one. If you change three things and it gets faster, you don't know which one helped. Four, re-run the same query, on the same data and the same compute, the same number of times. Five, compare. Keep the change only if it's faster and the results are identical. Otherwise, put the old value back. And six, write it down. The setting, the old value, the new value, and the times before and after.

## 15 timeit
Cell six is the reusable timer. Time it takes a function that builds the query. It runs it once without timing, as a warm up. Then it runs it five times, and returns the median. Collect is safe here, because the result is only four rows. For a large result, write to a table instead, because collect pulls every row to the driver.

## 16 classic
Cell seven is for classic compute only, the paid kind. Serverless won't let you set the threshold, so on Free Edition, skip to cell eight. Run one is the baseline, with the threshold at minus one, like the teammate left it. Run two changes one setting. The threshold goes back to ten megabytes. Run three changes one more setting, shuffle partitions from two hundred down to eight, and keeps the broadcast.

## 17 observed
Here's what we observed in the local Spark run, with four cores, median of five runs after a warm up. Run one, the baseline sort merge join, took one point four six seconds. Run two, with the threshold back at ten megabytes, switched to a broadcast hash join, and took zero point six seven seconds. That's about two point two times faster, because the five million orders no longer get shuffled. Run three, with eight shuffle partitions, took zero point five five seconds. That's only about one point two times faster again, because only the small aggregate still shuffled, and fewer partitions meant fewer tiny tasks. And all three runs returned the same four rows. One million two hundred fifty thousand orders in each state. On a real cluster with more data, eight partitions could be far too few. That's exactly why you measure, instead of copying a number.

## 18 answer_hook
So, back to the opening question. The answer is C. Set the threshold back to a size larger than the customers table, then re-run the same query and compare the time. Minus one turns automatic broadcast joins off, so Spark has to shuffle and sort both sides. In our run, Spark estimated the customers table at under one megabyte, well below the ten megabyte default. A is wrong, because more executors still shuffle both sides. B and D change the wrong suspect, with no evidence. Nothing pointed at the partition count or the driver memory.

## 19 trick
Here's the memory trick. One knob at a time. Then measure again.

## 20 free
So what works on Free Edition? Serverless notebooks and jobs let you set only a handful of Spark properties, and shuffle partitions is one of them. Its default there is auto, and you can change it and time the query before and after. You can ask for a broadcast with a hint, because a hint is part of the query, not a Spark config. And you can read the plan with explain, and check shuffle and spill in the query profile. You can't set the broadcast threshold, default parallelism, or executor and driver memory. Those are classic compute settings, on paid plans. Here's a still of the Free Edition compute page. The tabs are serverless, SQL warehouses and a few services, and the warehouse type is serverless. There's no classic cluster where you'd set them. On serverless, Databricks sizes the compute, and A Q E still switches small joins to broadcast at runtime.

## 21 fe_shuffle
Cell eight is the Free Edition version. Time the report with the defaults. Then set shuffle partitions to eight, and time it again. Then unset it, so it goes back to the default. On Free Edition, your before run will probably already show a broadcast hash join, because the threshold is at its default and A Q E is on. Your numbers will be different from mine. That's the point. Measure your own.

## 22 hint
Cell nine asks for the broadcast directly. Wrap customers in F dot broadcast inside the join. Spark gives a broadcast hint priority, even when the table is above the threshold. Locally, with the threshold still at minus one, the hint gave a broadcast hash join in zero point six seven seconds, the same as run two, with the same four rows. Cell ten is the same hint in SQL. Put the broadcast hint comment right after select, with the alias of the small table. It returns the four states, each with one million two hundred fifty thousand orders.

## 23 profile
Where do you see the evidence? On classic compute, open the Spark U I. Serverless doesn't have the Spark U I, so use the query profile instead. In both, check the join type, the rows, the shuffle bytes, and any spill. And look at the slowest task in a stage, not just the total time. That's how you spot our next trap.

## 24 skew
The second trap. More executors don't fix skew. Skew means one key has far more rows than the others. Say customer one oh four places most of the orders. After the shuffle, all of that customer's orders land in one partition, and one task has to process the whole thing. The other tasks finish early and wait. Doubling the workers adds more free slots, but it doesn't split that one big partition. The stage still waits for the same single task. What helps is splitting the work. A Q E skew join handling, on by default in Databricks, splits a skewed partition into smaller tasks, in a sort merge or shuffle hash join. A partition counts as skewed only when it's more than five times the median partition, and larger than two hundred fifty-six megabytes. Those are the defaults. And if the other side is small, a broadcast join avoids the shuffle, and its skew, entirely.

## 25 examq
Now an exam style question, one I wrote myself. A data engineer runs a nightly join of orders to customers on classic compute. In the Spark U I, one hundred ninety-nine of the two hundred tasks in the join stage finish in under a minute, and one task runs for forty minutes. Most orders belong to one customer. The engineer doubles the number of workers. What's the most likely result? A. The stage finishes in about half the time, because there are twice as many executors. B. Little changes, because the oversized partition is still processed by a single task. C. The job fails, because the shuffle partitions no longer match the executor count. D. Spark doubles shuffle partitions automatically, which removes the skew. Pause the video if you'd like to think.

## 26 examans
The answer is B. The slow stage is caused by skew. All the rows for the heavy customer go to the same shuffle partition, and one task processes one partition, no matter how many executors are free. More workers only add idle slots. Check that A Q E skew join handling is on, and that the partition passes its size thresholds, or broadcast the smaller side if it's small enough. A is the trap in this lesson. C is wrong, because the number of shuffle partitions doesn't have to match the executor count. And D is wrong, because adding workers doesn't change shuffle partitions.

## 27 snippet
Here's the practical takeaway, a re-measure log. For every change, write down the setting, the old value and the new value, the time before and after, the join type, and whether the results matched. Then decide if you keep it. If there's another suspect, start again. One knob, and measure again. This block is in the notebook and on the cheat sheet.

## 28 challenge
Your practice challenge. Question one. The threshold is minus one. What does that do, and which join shows up in the plan? Question two. On Free Edition, which of the four settings can you set, and how do you still get a broadcast join? Question three. Run three used eight shuffle partitions, and went from zero point six seven to zero point five five seconds. Should you use eight everywhere in production? Pause the video and write down your three answers.

## 29 answer
Here's the explanation. Question one. Minus one turns automatic broadcast joins off, so the plan shows a sort merge join, with both sides shuffled. Locally, that was the slow one point four six second run. Question two. Only shuffle partitions. The threshold, default parallelism and memory are classic compute settings. To still get a broadcast, put a hint in the query, F dot broadcast in Python, or the broadcast hint in SQL. Question three. No. Eight worked for four local cores and a four row result. On a real cluster with more data, eight could be far too few, and tasks could spill. Measure on your own data and compute, and check that the results match.

## 30 close
Let's recap. Shuffle partitions controls DataFrame and SQL shuffles, and the open source default is two hundred. Default parallelism is for R D Ds. Executor and driver memory are set when the compute starts. The broadcast threshold defaults to ten megabytes, and minus one turns it off. More executors don't fix skew. And on Free Edition, you can set shuffle partitions and use broadcast hints. The rest is classic compute only. Here's the memory trick again. One knob at a time. Then measure again. Next time, in lesson thirteen, we cover Lakeflow Jobs, tasks and dependencies. The notebook and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub. Thanks for watching Build and Teach.
