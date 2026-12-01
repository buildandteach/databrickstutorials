# A15 Job triggers: scheduled, file arrival and table update — narration script

Databricks Data Engineer Associate exam prep, Lesson A15. Exam guide Aug 2026, Section 4 Working with Lakeflow Jobs (16%).

## 01 hook
Exam question. A two A M schedule loads vendor files, but some nights the files land late. The run is green, and the dashboard is missing a day. What should you change?

## 02 welcome
Welcome to Build and Teach. Today we'll learn job triggers in Lakeflow Jobs. Scheduled, file arrival, and table update, and how to let the data start the job.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson fifteen of our Databricks Data Engineer Associate series. It covers two objectives in section four, Working with Lakeflow Jobs, which is sixteen percent of the exam. One, implement job schedules with an understanding of trigger types. Scheduled, file arrival, and table update. Two, choose between time based and data driven triggers. The second one is where the scenario questions come from. Databricks Free Edition works for this lesson. Its jobs limit is five concurrent job tasks per account, and job triggers aren't listed as unsupported. Our file arrival trigger watches a volume in the workspace catalog. I'll flag the few paid plan features as we go.

## 05 recap
A quick recap. Lessons A three and A four showed copy into and auto loader, which skip files they already loaded. Lesson A thirteen built the nightly orders job. Ingest orders, then silver orders, then gold daily sales. Lesson A fourteen added retries, and made the ingest a merge, so it's safe to rerun. Today, we decide what starts the job. If you're new to Databricks, the Foundations videos walk through the basics more slowly. They're linked in the description.

## 06 types
A trigger decides when a job run starts. You add one under schedules and triggers, with add trigger, or with the schedule, trigger, or continuous fields in the Jobs A P I. Scheduled starts a run at a clock time or interval. That's time based. File arrival starts a run when new files land in a Unity Catalog volume or external location. Table update starts a run when a monitored table is updated. Those two are data driven. Continuous starts a new run as soon as the last one ends. And with no trigger, someone clicks run now. Model update and job completion triggers also exist, in beta, but the exam names the first three.

## 07 scenario
Here's the on the job version. The retail orders data continues. A vendor drops the night's orders C S V files into the landing folder of a volume. Most nights they land around one thirty, so someone scheduled the job for two A M. Some nights the vendor is late. The job starts at two, finds no new files, loads nothing, and ends green. The files land at two forty, and sit there until the next night. The dashboard is a day behind, and nothing failed, so nobody is told.

## 08 trap
That's the trap. A schedule is a guess about when the data is ready. When the guess is wrong, the job doesn't wait. It just runs early. Loading zero new rows is a success, so there's no error to alert on. And moving the schedule to three A M only moves the guess.

## 09 design
This lesson splits the work into two jobs, each started by the data it needs. Job one, orders ingest, has a file arrival trigger on the landing folder. It runs ingest orders, then silver orders, which writes the silver orders table. Job two, orders gold, has a table update trigger on silver orders. It runs gold daily sales, then refreshes the sales dashboard. The tasks are the same ones from lessons A thirteen and A fourteen. Only the triggers are new.

## 10 schedule
Let's start with the clock. A scheduled trigger has two types. Simple is an interval, for example every twelve hours, and the scheduler picks the first run time. Advanced takes a period, a start time, and a time zone. Tick show cron syntax to edit it as Quartz cron, which has a seconds field first. So two A M every day is zero, zero, two, star, star, question mark. In the Jobs A P I, that's the schedule field. Three facts from the docs. There are at least ten seconds between scheduled runs. With daylight saving time, an hourly job can be skipped or look late when the clocks change, so for every hour exactly, choose U T C. And a scheduled run can occasionally start several minutes late, so it's not for low latency jobs.

## 11 schedule_when
So when is a schedule right? When the data is ready at a known time, or when the business wants a run at a fixed time, for example a report that must go out at six thirty A M. That's time based on purpose. It's the wrong choice when the data arrives at irregular times. A late vendor, an upstream job that runs long, or a backfill during the day.

## 12 nb_setup
Let's see it in the notebook. Notebook cell one stops if bronze, silver or gold already exists, so nothing of yours is touched. Then it creates the three practice schemas. In notebook cell two, we create a landing volume in bronze, and the orders folder inside it. That's the folder the file arrival trigger will watch. We also create an empty bronze orders table. Notebook cell three is the safe ingest from lesson A fourteen, a merge on order I D. Notebook cell four adds helpers. Ingest orders runs the merge, and returns the number of new rows. Land file writes a C S V file, the way the vendor would. And run SQL file runs the silver and gold files from lesson A thirteen.

## 13 nb_night
In notebook cell five, night one goes to plan. The vendor's file with four fictional orders from November twenty ninth lands, we ingest it, and build silver. We observed four new rows. Notebook cell six is night two at two A M. The vendor is late, so there are no new files yet. The cell does what the scheduled run would do. We observed zero new rows, and no error. In a job, that run ends green. This isn't a job run, and it's observed in a local Apache Spark run, not on Databricks.

## 14 nb_late
In notebook cell seven, the late files land at two forty. Three files at once, with two orders each. Notice the file names. Each one has the date and a part number, so every file is new. Notebook cell eight is the run that the new files would start. We ingest, then build silver and gold. We observed six new rows. Gold shows November twenty ninth with four orders and one hundred seven dollars fifty, and November thirtieth with six orders and one hundred twenty dollars. With a file arrival trigger, this run starts minutes after two forty, not the next night.

## 15 answer_hook
So, back to the opening question. The answer is B. Replace the schedule with a file arrival trigger on the landing folder. The job then starts when new files actually arrive, instead of at a clock time that only guesses when the data is ready. A is wrong, because three A M is still a guess. C is wrong, because nothing failed, so retries never run. And D is wrong, because continuous is for always on streaming, not a nightly batch of files.

## 16 trick
Here's the memory trick. Schedules guess. Data triggers know. If the data decides when it's ready, let the data start the job.

## 17 fa_how
Now the file arrival trigger. In the Jobs U I, open the job, click add trigger, and choose file arrival. Enter the storage location, optionally open the advanced options, click test connection, then save. You need read on the storage location, and can manage on the job, and Unity Catalog must be enabled. In the Jobs A P I, it's a trigger field with a file arrival block. The U R L is the landing folder, and wait after last change is sixty seconds. We'll see why in a moment. The same block is in the orders ingest job file in the lesson folder.

## 18 fa_facts
Here are the facts the exam likes. The trigger checks for new files about every minute, best effort, including all subfolders. The path can't contain wildcards, such as a star or a question mark. Only new files start runs. Overwriting a file with the same name doesn't, so ask for unique file names. Without file events, a workspace can have at most fifty of these jobs, and the path can hold up to ten thousand files. File events are set up on an external location, and Free Edition doesn't support custom storage, so treat external locations and file events as paid plan features. In Free Edition, use a volume in the workspace catalog. And the trigger adds no cost beyond listing the files.

## 19 fa_timing
Two advanced options control how many runs you get. Wait after last change waits this long after the newest file before it starts a run, and each new file resets the timer. Use it when files arrive in a batch. Our vendor drops three files within a few seconds, so sixty seconds means one run for the whole batch. Minimum time between triggers is a cooldown. Nine hundred seconds means no more than one run every fifteen minutes. You can set either one, or both. With both, the trigger waits for the batch to finish landing, and still starts no more than one run every fifteen minutes.

## 20 nb_model
In notebook cell nine, a small function models the documented rules. It's plain Python, not Databricks. Every poll, it looks for files that arrived since the last run. If the newest one is younger than the wait, it waits. If the last run is inside the cooldown, it waits again. Otherwise it starts a run. It's a model, not a promise. In notebook cell ten, the three late files arrive fifty, fifty eight and sixty six seconds after two forty. With no wait, we observed two runs, and the first one has only two of the three files. With a sixty second wait, there's one run, at two forty three. And with a fifteen minute cooldown, an extra file five minutes later waits until two fifty eight. That's from a local Python run.

## 21 nb_newfiles
Now the overwrite rule. In notebook cell eleven, we list the folder, re send file three with the same name, and list it again. The set of new names is empty. On a location without file events, that overwrite doesn't start a run. We're only listing the folder here, not running the trigger. In notebook cell twelve, a file with a new name arrives, for December first. Now the difference has one name, and the ingest loads one new row. The trigger only says new files are here. The job still has to load only the new rows, which the merge does. The docs also suggest auto loader, from lesson A four.

## 22 tu_how
Now the gold job. A table update trigger starts a run when a monitored table is updated, for example by a write, a merge, or a delete. To add it, open the job, click add trigger, choose table update, and add the tables. With more than one table, trigger when chooses between any table is updated, and all tables are updated. Then click test trigger, and save. In the Jobs A P I, it's a table update block, with the table names and a condition. Any updated, or all updated, which waits for every monitored table. The same block is in the orders gold job file.

## 23 tu_facts
The facts that show up in questions. It can watch Unity Catalog managed Delta and Iceberg tables, external Delta tables, materialized views, streaming tables, and views on supported tables. Up to twenty five tables, but more than ten needs file events on every table, so plan on ten or fewer in Free Edition. The job's run as identity needs select on each table, plus use catalog and use schema. Without it, the trigger fails to evaluate, and the job doesn't run. It has the same two advanced options. And the run can read which tables changed, through the updated tables dynamic value reference.

## 24 nb_history
What does the trigger see? In notebook cell thirteen, describe history on silver orders shows two versions. Version zero is night one, and version one is night two. Every write is a new commit. A table update trigger on silver orders sees the new version, and starts the orders gold job. That history is observed in a local Delta Lake run, and the trigger behavior is expected from the docs.

## 25 tu_why
Why not just add gold to the end of job one? You can, and lesson A thirteen did. A table update trigger fits better when silver orders has more than one writer, like a daytime backfill or another team's job. Any writer updates the table, and gold runs. No change, no run. Gold follows the table, not one particular job.

## 26 continuous
Continuous mode starts a new run as soon as the previous one finishes or fails. It's meant for always on streaming. Only one instance runs at a time, with a gap under sixty seconds. You can't use task dependencies or retry policies. It retries the whole job with exponential backoff, and the task retry mode, on failure by default, retries failed tasks. On serverless, which is all Free Edition has, continuous jobs work with bounded streaming triggers, such as available now. A nightly batch of files isn't a stream, so continuous isn't our answer.

## 27 more
Two more things. Multiple triggers are in beta. A job can have up to five, and any one starts a run, for example a table update trigger plus a backup schedule. Continuous can't be combined with others. And by default only one run of a job can be active. If queueing is off, runs over that limit are skipped.

## 28 checklist
Here's the checklist. Before you save a job, answer these in order. One, what tells you the data is ready? Files landing point to file arrival. A table update points to table update. Only a known, reliable time points to a schedule. Two, is the time fixed by the business? Then use a schedule, and make sure the data is ready before then. Three, do files come in a batch? Set wait after last change. Four, who writes the upstream table? If more than one job or person does, trigger on the table. Five, is it safe to run twice? Data driven triggers can start more runs, so keep the load idempotent, with a merge, copy into, or auto loader. And six, is it really always on? Only then use continuous.

## 29 snippet
Here's the reusable snippet. It turns the checklist into a Jobs A P I trigger block, in plain Python. Always on returns a continuous block. Then the data driven cases. A path returns a file arrival block, with the wait if you pass one. A table, or a list of tables, returns a table update block, with the any or all condition. Only then the clock. A ready at time returns a Quartz cron schedule. With no readiness signal, it raises an error. Decide what ready means before you pick a trigger.

## 30 snippet_run
In notebook cell fifteen, we build the trigger for both jobs, and a six thirty report. Then we compare them with the trigger blocks in the two job files from the lesson folder. And we call it once with no readiness signal. Here's what we observed. The report gets the schedule zero, thirty, six, star, star, question mark. Both job files match. And the empty call says, say how the data becomes ready. I also checked that each block parses with the Databricks S D K for Python. That checks the field names only, not a run.

## 31 examq
Now an exam style question, one I wrote myself. The orders gold job runs gold daily sales, then refreshes the sales dashboard. Silver orders is written by the file triggered orders ingest job, and sometimes by a manual backfill that a data engineer runs during the day. Gold must refresh after every change to silver orders, and should not run when nothing changed. Which trigger should orders gold use? A. A scheduled trigger thirty minutes after the usual ingest time. B. A file arrival trigger on the landing folder. C. A table update trigger on silver orders. D. A continuous trigger. Pause the video if you'd like to think.

## 32 examans
The answer is C. A table update trigger starts the job when the monitored table is updated, no matter which job or person wrote it. So both the nightly load and the backfill refresh gold, and nothing runs when the table didn't change. A is a time based guess that runs even on quiet days, and misses daytime backfills. B fires when files land, before silver orders has written anything, and it never sees the backfill. And D keeps the job running all the time, which is meant for always on streaming.

## 33 card
Here's the practical takeaway, a trigger review card. For each job, write the signal that says the data is ready, then the trigger. Orders ingest is ready when files land, so file arrival, with a sixty second wait. Orders gold is ready when silver orders changes, so table update, any updated. And the six thirty report is a business time, so a schedule. This card is on the cheat sheet.

## 34 challenge
Your practice challenge. Question one. A vendor drops six order files within about twenty seconds, once a night. You want one job run per night, not six. Which file arrival setting fits best? Question two. Every night the vendor overwrites a file called orders dot C S V with a new file of the same name. The location has no file events, and the trigger never starts a run. Why? Question three. A table update trigger watches silver orders and silver customers. The gold job should run only after both tables have been updated. What do you set? Pause the video and write down your three answers.

## 35 answer
Here's the explanation. Question one. Wait after last change, set to sixty seconds. Each new file resets the timer, so the run starts once sixty seconds pass with no new files, after the whole batch has landed. Question two. Only new files start runs. Overwriting a file with the same name doesn't count, so use unique file names, such as a date in the name. Question three. Trigger when, all tables are updated. That waits for every monitored table. Any table is updated would start a run after either one.

## 36 close
Let's recap. A schedule is time based, a guess about when the data is ready. A file arrival trigger fires only for new files, and wait after last change turns a batch into one run. A table update trigger waits for any or all tables, and needs select for the run as identity. And continuous is for always on streaming. Here's the memory trick again. Schedules guess. Data triggers know. Next time, in lesson sixteen, we cover managed versus external tables. The notebook, the job files and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A fifteen folder. Thanks for watching Build and Teach.
