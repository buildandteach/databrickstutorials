# A14 Jobs control flow: retries, If/Else and For Each — narration script

Databricks Data Engineer Associate exam prep, Lesson A14. Exam guide Aug 2026, Section 4 Working with Lakeflow Jobs (16%).

## 01 hook
Exam question. A nightly load task retried twice, and now every order is in bronze three times. What's the best fix?

## 02 welcome
Welcome to Build and Teach. Today we'll learn jobs control flow. Retries, if else, and for each, and how to retry only what's safe to rerun.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson fourteen of our Databricks Data Engineer Associate series. It covers one objective in section four, Working with Lakeflow Jobs, which is sixteen percent of the exam. Implement control flows, meaning retries and conditional tasks such as branching and looping, using Lakeflow Jobs for pipeline orchestration. Databricks Free Edition works for this lesson. Its jobs run on serverless compute, and the jobs limit is a maximum of five concurrent job tasks per account. Keep that number in mind for later.

## 05 recap
A quick recap. In lesson A thirteen, the nightly orders job was a straight chain. Ingest orders, then silver orders, then gold daily sales. Today it learns to retry, to branch, and to loop. If you're new to Databricks, the Foundations videos walk through the basics more slowly. They're linked in the description.

## 06 tools
Lakeflow Jobs gives you one tool for each part of that objective. For retries, there's a retry policy on a task. Branching is the if else condition task, which runs the true or the false branch. Branching on failure uses run if conditions, from lesson A thirteen. And looping is the for each task, which runs one nested task for each input.

## 07 scenario
Here's the on the job version. Tonight the job needs three new behaviors. One, retry the ingest orders task twice, because reading the landing folder sometimes fails for a passing reason. Two, if new order files arrived, run silver and gold. On a quiet night, skip them. Three, for each region, land a daily sales file. The regions are the customer states, Texas, Colorado and Oklahoma. Plus one task that only runs when something breaks, notify on failure.

## 08 graph
Here's the finished graph. Ingest orders has two retries. Then a condition task called has new orders checks whether new rows is greater than zero. Silver orders depends on its true outcome, and gold daily sales depends on silver. After gold, a for each task called land region files loops over Texas, Colorado and Oklahoma. And notify on failure depends on ingest, silver, gold and the loop, with run if set to at least one failed.

## 09 retry_how
A retry policy reruns a task when it fails. In the Jobs U I, you open the task, click add next to retries, and set the number of retries and the wait between them. In the Jobs A P I, that's max retries, where zero means never and minus one means without a limit. For most job configurations, the default is no retries. But serverless jobs auto optimize retries by default. So a serverless task can be retried even with no retry policy. Free Edition is serverless only, so this applies there too. For a task that must run at most once, uncheck enable serverless auto optimization in the retry policy dialog. The retry interval is measured from the start of the failed run to the start of the retry. And if you set both a timeout and retries, the timeout applies to each retry.

## 10 trap
Now the trap. Idempotent means that running a task twice leaves the same result as running it once. A retry reruns the whole task from the start, so a task that isn't idempotent can do its work twice. This ingest isn't safe to retry. It inserts everything in the landing folder into bronze orders. If the task fails after the insert has committed, for example in a later cell, the retry inserts the same orders again. The run ends green, and bronze has last night's orders twice. More retries make it worse, not better.

## 11 merge
Make the task idempotent first, then add the retries. In the ingest task notebook, a merge on order i d only inserts orders that are not already in the table. So a second run adds nothing. The notebook also counts the new rows, and saves the count as a task value called new rows, for the if else task. For real volumes of files, copy into and auto loader, from lessons A three and A four, are also safe to rerun, because they skip files they already loaded.

## 12 nb_setup
Let's see it in the notebook. Notebook cell one stops if bronze, silver or gold already exists, so nothing of yours is touched. Then it creates the three practice schemas. In notebook cell two, we create a landing volume in bronze, and write one file with four fictional orders from November twenty ninth. In notebook cell three, we create an empty bronze orders table, and a small silver customers table. Customers one oh one and one oh four are in Texas, one oh two is in Colorado, and one oh three is in Oklahoma.

## 13 nb_unsafe
In notebook cell four, we put the unsafe insert into a string. Then we run it three times, the way a first try and two retries would. This isn't a job run. Then we count. We observed twelve rows, but only four distinct orders. Every order is in bronze three times. That's observed in a local Apache Spark run, not on Databricks.

## 14 nb_safe
In notebook cell five, we put the merge from the ingest notebook into a string. In notebook cell six, a small function counts the rows before and after the merge, and returns the difference. That's new rows. We empty bronze, then call it twice. The first call is the real run, and the second is a retry. We observed four, then zero. Bronze has four rows. The retry was harmless.

## 15 answer_hook
So, back to the opening question. The answer is B. Make the ingest idempotent, for example with a merge on order i d, and keep the retries. Remember, a retry reruns the whole task. Each insert had already committed, so every attempt added the orders again. With the merge, a retry is harmless. A is wrong, because more retries are more chances to duplicate. C is wrong, because a for each task changes nothing about the insert. And D is wrong, because run if changes when downstream tasks run, not what the ingest writes.

## 16 trick
Here's the memory trick. Safe to rerun, safe to retry. If running it twice changes the result, don't retry it yet. Fix the task first.

## 17 ifelse
Now branching. An if else condition task compares two operands with one operator. Equals, not equals, greater than, greater than or equal, less than, or less than or equal. An operand can be a fixed value, a job parameter such as run mode, or a task value such as new rows from the ingest orders task. Task values hand a small result to later tasks. You set them with task values dot set, and the value must be valid JSON, up to forty eight kilobytes. Here's a detail from the docs. Equals and not equals compare as strings. So twelve point zero equals twelve is false. The other four operators compare as numbers. So twelve point zero, greater than or equal to twelve, is true. And new rows greater than zero is a numeric comparison.

## 18 ifelse_json
To build the branch in the U I, add the if else condition task. Then select it, and click add task. The new task's depends on defaults to has new orders, true. Choose has new orders, false, for a task that should run on the false branch instead. In the Jobs A P I, the condition task has an operator, greater than, and a left and a right operand. The branch is an outcome on the dependency. Silver orders depends on has new orders, with outcome true. On a quiet night, new rows is zero, the condition is false, and the true branch is skipped. The run details show the condition result. One more thing. An if else task fails if the upstream task that provides its condition value is disabled.

## 19 nb_cond
In notebook cell seven, a small Python function models those documented rules, so you can try them. We observed false, then true, for the twelve point zero examples. And four greater than zero is true, while zero greater than zero is false.

## 20 runif
If else branches on a value. Run if branches on what happened upstream. Notify on failure depends on ingest orders, silver orders, gold daily sales, and land region files, with run if set to at least one failed. On a good night, none of them failed, so the condition isn't met, and the task is marked excluded, and skipped. Upstream tasks marked excluded count as successful for run if. So on a quiet night, when the true branch is skipped, the alert stays quiet too. If ingest orders still fails after both retries, the notification runs. Retries come first, then the fail path.

## 21 loop_hidden
Now looping. The tempting way to land the regional files is a loop inside one notebook. For each region in Texas, Colorado and Oklahoma, land the region file. It works on a good night. On a bad night, the job shows one failed task. You have to read the notebook output to learn which region failed. And a retry reruns every region, including the ones that already finished.

## 22 foreach
A for each task puts the loop in the job instead. It has two parts. The for each task, which holds the list of inputs, and a nested task, which runs once per input. In the U I, add a task of type for each. In inputs, enter a JSON array, or use a task value or a job parameter. The concurrency setting is how many iterations run at the same time. The default is one. The nested task can be any standard task type, but not another for each. In its parameters, input in double curly braces is the current item. For a list of objects, use input dot field. In the Jobs A P I, it's a for each task with the inputs, a concurrency of three, and a nested notebook task whose region parameter is set to input.

## 23 nested
Here's the nested notebook. It reads the region parameter, totals that region's orders by day, and overwrites only that region's folder. Running it twice gives the same file. So each iteration is safe to retry too.

## 24 nb_region
In notebook cell eight, we run the same silver and gold SQL files as lesson A thirteen. Gold shows November twenty ninth, with four orders and one hundred seven dollars fifty in sales. In notebook cell nine, the nested notebook's query becomes a function. We land Texas twice. The second call is a retry of one iteration, and it overwrites the same folder. In notebook cell ten, we land Colorado and Oklahoma too, and read each file back. Texas has two orders and sixty dollars. Colorado has one order and thirty five fifty. Oklahoma has one order and twelve dollars. Texas still has two orders, not four, so the retry was harmless.

## 25 foreach_facts
What you get from the graph version. Each iteration is its own task run. The run page shows each region separately. Concurrency is a setting, not code. Three regions with a concurrency of three stay under the Databricks Free Edition limit of five concurrent job tasks. A longer list works too, with the concurrency at five or fewer. Downstream tasks depend on the for each task, not the nested task. Typed inputs are limited to five thousand characters. A task value reference can hold up to forty eight kilobytes, so a long list should come from a task value. And like the if else task, a for each task fails if the upstream task that provides its inputs is disabled.

## 26 checklist
Before you save a job with control flow, check these five things. One, idempotent retries. If a task with retries runs twice, is the result the same? If not, fix the task, or remove the retries. On serverless, also decide about auto optimization retries. Two, branch in the graph. Decisions go in an if else condition task. Check which tasks hang off the true outcome, and which off the false. Three, the fail path. One alert task with run if at least one failed. Four, the loop grain. One iteration per independent unit, such as one region, so it can fail and be retried alone. And five, concurrency. For each concurrency, plus everything else running in the account, stays at five or fewer on Free Edition.

## 27 snippet
Here's the reusable snippet. It checks a job's task list against points one, three and five before you save it. It's plain Python, and it doesn't call Databricks. The first part collects the task keys, and the nested tasks inside each for each. Then, point one. Any task with retries that isn't in your idempotent set is a problem, including nested tasks. Point five. Each for each concurrency is checked against five, and a missing concurrency counts as one. Every condition task also needs at least one task on its true outcome. And point three. If no task has run if at least one failed or all failed, there's no fail path. Dependencies on tasks that don't exist are flagged too.

## 28 snippet_run
In notebook cell twelve, we check the job JSON from the lesson folder three ways. As it is. With ingest left out of the idempotent set. And a broken copy, with no notify task and a concurrency of eight. Here's what we observed. The job file returns an empty list. With ingest left out, we get, ingest orders retries but is not idempotent. And the broken copy returns two problems. Land region files runs eight iterations at once, and no fail path. The snippet can't tell whether your code is really idempotent. You pass that in yourself.

## 29 examq
Now an exam style question, one I wrote myself. The nightly orders job should run silver orders and gold daily sales only on nights when ingest orders loaded new orders. The ingest notebook already saves the number of new rows as a task value called new rows. What should you add to the job? A. Set run if on silver to at least one succeeded. B. Add an if else condition task that checks new rows greater than zero, and make silver depend on its true outcome. C. Add an if statement inside the silver notebook. D. Add a for each task over new rows. Pause the video if you'd like to think.

## 30 examans
The answer is B. An if else condition task that checks new rows greater than zero, with silver depending on its true outcome. The branch then lives in the job's task graph, where the run details show the condition and which way it went. A is wrong, because run if looks at whether upstream tasks succeeded or failed, not at a value. C hides the branch inside notebook code, and silver still runs, and looks like it did work. And D is wrong, because for each loops over a list. It doesn't branch.

## 31 card
Here's the practical takeaway, a review card. Before you save the job, write a line for each task. Ingest has two retries, so it must be idempotent. Has new orders checks new rows. Silver hangs off its true outcome. The loop has a concurrency of three, and each iteration overwrites only its own region. And notify on failure runs if at least one failed. This card is on the cheat sheet.

## 32 challenge
Your practice challenge. Question one. An if else task checks whether the batch size job parameter equals twelve, and the parameter is set to twelve point zero. Is the result true or false? Question two. A for each task has no concurrency set. How many iterations run at the same time? Question three. A publish exports task must wait until every iteration of the land region files for each task has finished. What should it depend on? Pause the video and write down your three answers.

## 33 answer
Here's the explanation. Question one. False. Equals and not equals compare the operands as strings, so twelve point zero equals twelve is false. Question two. One. Concurrency defaults to one, so iterations run one at a time unless you raise it. Question three. The for each task itself, land region files. Downstream tasks depend on the for each task, not on the nested task.

## 34 close
Let's recap. A retry reruns the whole task, so only retry tasks that are idempotent. On serverless, retries are auto optimized by default, and you can turn that off. If else compares two operands, and equals compares strings. Run if at least one failed is the fail path. And for each runs one nested task per input, with a default concurrency of one. Keep loops and branches in the job graph, not hidden in notebook code. Here's the memory trick again. Safe to rerun, safe to retry. Next time, in lesson fifteen, we cover job triggers. Scheduled, file arrival, and table update. The notebook, the job files and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A fourteen folder. Thanks for watching Build and Teach.
