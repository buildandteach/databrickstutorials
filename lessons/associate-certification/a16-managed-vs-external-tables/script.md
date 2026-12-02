# A16 Managed vs. external tables — narration script

Databricks Data Engineer Associate exam prep, Lesson A16. Exam guide Aug 2026, Section 7 Governance and Security (15%).

## 01 hook
Exam question. A teammate drops a managed table, and the dashboard is empty. What's the fastest fix?

## 02 welcome
Welcome to Build and Teach. Today we'll learn managed versus external tables in Unity Catalog, exactly what a drop deletes, and how to convert one.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson sixteen of our Databricks Data Engineer Associate series. It covers the first objective in section seven, Governance and Security, which is fifteen percent of the exam. Differentiate between managed and external tables in Unity Catalog, and perform the basic operations on them. Create, modify, delete, and convert between the two types. The exam likes the delete part, because the same command does two different things. Here's the Free Edition flag. The managed half of this lesson works in Databricks Free Edition. External tables need an external location on cloud storage that you connect yourself, and Free Edition doesn't support custom workspace storage locations. So external tables, and the set managed conversion, need a paid workspace. We'll show that part as S Q L and explain it, but we won't claim to run it in Free Edition.

## 05 recap
A quick recap. Lessons A thirteen to A fifteen built the nightly orders job, and chose what starts it. That job rebuilds gold daily sales, the table behind the sales dashboard. Today we look at where that table's files live, and what a drop does to them. If you're new to Databricks, the Foundations videos walk through the basics more slowly. They're linked in the description.

## 06 idea
Here's the big idea. Every table has data files in cloud storage, and one question separates the two table types. Who manages the files? A managed table's files live in the managed storage location of its schema or catalog, and Unity Catalog manages them. Reads, writes, storage, layout, and optimization. You create it with no location clause, and Databricks recommends it as the default. An external table points at a location you give, inside an external location registered in Unity Catalog. Unity Catalog manages only the metadata. You manage the lifecycle, the layout, and the location. You create it with a location clause. Managed tables are Delta Lake by default, or Apache Iceberg. External tables also allow C S V, Jason, Avro, Parquet, and O R C. Use external for data that isn't compatible with managed tables, or that tools outside Databricks must read by path. Managed tables also get features external tables don't, such as predictive optimization, on by default, and automatic file deletion after a drop.

## 07 scenario
Here's the scenario. The retail orders data continues. Two kinds of data sit side by side. Gold daily sales is the curated table behind the sales dashboard. The nightly job rebuilds it, Databricks is the only writer, and nobody outside Databricks needs its files. That one should be managed. The vendor's raw orders drop zone is a folder of C S V files in cloud storage, which the vendor writes to directly. In a paid workspace, you'd register it as an external table, so a drop can never delete the vendor's source files. The S three path here is only an example. In Free Edition, lesson fifteen kept these files in a volume instead.

## 08 nb_setup
Let's see the managed half in the notebook. Notebook cell one stops if a schema named gold already exists, so nothing of yours is touched. Then it creates the gold schema in the workspace catalog. In notebook cell two, we create gold daily sales with no location clause. So it's a managed table, in Delta Lake format. Then it inserts three fictional rows. November twenty ninth in Texas and Oklahoma, and November thirtieth in Texas. The twenty ninth adds up to one hundred seven dollars and fifty cents.

## 09 create_ext
Now the external version. This part needs a paid workspace, so we only show it. It's the same create table, with a using clause for the C S V format, an option for the header row, and a location. That location must sit inside an external location registered in Unity Catalog. Use a unique folder for each table.

## 10 create_rules
Privileges differ too. Both types need use catalog, use schema, and create table on the parent schema. An external table also needs create external table on the external location that covers the path. And you can't create an external table in a location that overlaps the location of managed tables. In PySpark, the same rule holds. Save as table makes a managed table. Adding the path option before save as table makes an external one.

## 11 nb_check
Before you touch a table, check its type. For one table, describe extended. Look at the type row, and the location row. We expect managed, and a delta provider. For many tables at once, query information schema tables, which has a table type column. We expect gold daily sales to say managed. In a paid workspace, vendor raw orders drop would say external. Catalog Explorer shows the same thing on the table's Details tab, under About this table. These outputs are expected from the docs, not recorded from a run.

## 12 modify
Modify is the easy one. Alter table works the same for both types, because you make the change through Unity Catalog, by table name. In notebook cell five, we add a column, set a table property, and add a comment to the table. One external table catch from the docs. If a client outside Databricks, or path based access inside Databricks, changes an external table's metadata, Unity Catalog doesn't sync it automatically. Databricks recommends against that. If it happens, run m s c k repair table, with sync metadata, to bring the schema up to date. Managed tables don't support path based access at all. Use the three level name.

## 13 delete
Delete is where the two types split. This is the trap the exam likes. Drop table on gold daily sales, the managed table, removes the table, and its data files are deleted after the recovery period. Drop table on the external vendor table removes the metadata, and the files stay in the bucket. In detail. A dropped managed table stays recoverable for seven days by default. After that, an asynchronous purge process deletes the underlying files from your cloud tenant. For an external table, Unity Catalog removes the metadata and doesn't delete the files. If you really want that data gone, you delete the files in storage yourself. And to drop either one, you must be the owner, or have manage on the table.

## 14 nb_drop
Now the hook, in the notebook. In notebook cell six, we drop gold daily sales, and the dashboard is empty. Then show tables dropped lists what Unity Catalog can still bring back, with each table's I D. In notebook cell seven, we run un-drop table, and it recovers the table. We expect the three rows back. That works inside the recovery period, for managed and for external tables. These outputs are expected from the docs, not recorded from a run.

## 15 undrop_facts
Here are the un-drop facts. It recovers managed and external tables. Privileges, the column spec, and properties come back. Primary and foreign key constraints don't, so add them again. If a new table with the same name already exists, rename it first. To un-drop an external table you also need create external table on the external location, and that location must still exist. The recovery period can be set per catalog or schema to zero, meaning no recovery, or seven to thirty days, with alter schema retain dropped. That setting is in public preview. For a gold table that a dashboard depends on, the docs recommend create or replace table over dropping and re creating, because replace keeps the table history and the granted privileges.

## 16 answer_hook
So, back to the opening question. The answer is B. Undrop table brings the managed table back, as long as you're inside the recovery period, seven days by default. A is wrong, because restore table rewinds a table that still exists, and a dropped table doesn't. C is wrong, because set managed converts an external table. And D is wrong, because creating a new table at the old path isn't a recovery.

## 17 trick
Here's the memory trick. Whoever manages the files decides what drop deletes. Managed means Unity Catalog manages them, so drop deletes them after the recovery period. External means you manage them, so drop leaves them.

## 18 convert
Last operation, convert. Databricks recommends managed tables in most cases, and gives you a command to move an external Delta table over. Alter table, set managed. This needs a paid workspace, so we only show it. The facts. The table must be Delta Lake. You need Databricks Runtime seventeen point three L T S or above, or serverless compute. And you must own the table, or have the manage privilege on it. It keeps the table name, settings, permissions, views, and history. It copies the data and the Delta transaction log to the managed location with no downtime, then switches over with a brief pause for writers. Restart any streaming jobs afterward. For an external table, don't add move or copy. Those options are for foreign tables only, and adding them fails. You could also use create table as select into a new managed table, but Databricks recommends set managed, because it keeps the name, permissions, and history, and it can be rolled back.

## 19 unset
And if something breaks, you can go back. Databricks keeps the old data in the external location for fourteen days. Alter table, unset managed, points the table back at its original location, and keeps the writes made while it was managed. There's no set external command. For a table that was never converted, going from managed to external means creating a new external table from a query, with a location. The vendor's C S V drop zone can't use set managed at all, because it's not Delta. When you want that data managed, load it into a managed bronze table with copy into or auto loader, from lessons A three and A four. And leave the vendor's files where they are.

## 20 checklist
Here's the checklist. Ask these before you create a table, and again before you drop or convert one. One, who owns the storage? If only Databricks writes the data, make it managed. If a vendor, another team, or another tool owns the files, register them as external. Two, what should drop do? If the files must survive a drop, the table should be external. Three, who reads the files directly? Tools outside Databricks that must read by path point to external. Unity Catalog privileges aren't enforced on direct file access. Four, what format is it? Delta or Iceberg can be managed. Existing C S V, Jason, or Avro files stay external, or get loaded into a managed table. Five, when do you convert? When an external Delta table is now owned by Databricks, run set managed, and you have fourteen days to unset it. Six, before any drop, check the type and the recovery period.

## 21 snippet
Here's the reusable snippet, the pre drop check. Run it before a cleanup. Notebook cell eight builds the query. It lists every table in a schema, its type, and in plain words what a drop would do to its files. A managed table says drop deletes files after recovery. An external table says drop removes metadata only. Then notebook cell nine runs it for gold, and describes the schema, which includes a recovery period hours row. We expect daily sales as managed. Plain S Q L, and it changes nothing.

## 22 examq
Here's an original exam style question. Silver customers ext is an external Delta table that the team registered two years ago. Today only Databricks jobs write to it, and the team wants predictive optimization, and automatic cleanup of dropped data. They must keep the table name, the grants on it, and its history, with as little downtime as possible. What should the data engineer do? A, create table as select into a new table, then drop the old one. B, alter table, set managed. C, set managed copy. Or D, drop the table, and un-drop it as managed. Pause the video if you want to think about it.

## 23 examans
The answer is B. Set managed converts an external Delta table and keeps the name, settings, permissions, and history, with minimal downtime. You can roll it back with unset managed within fourteen days. A creates a new table under a new name, so the grants and history don't come along. C fails, because move and copy are for foreign tables only. And D just restores the same external table. The un-drop command doesn't change the table type.

## 24 card
Here's your practical takeaway, a review card. Who writes the files? Only Databricks, managed. A vendor or another tool, external. What should drop do? Managed files go after seven days. External files stay. Before any drop, describe extended, or check table type. Dropped by mistake? Undrop table, inside the period. And if Databricks owns an external table now, set managed, and unset it within fourteen days.

## 25 challenge
Your practice challenge. Question one. Which create table clause makes a table external, and what do you get without it? Question two. You run drop table on the external vendor raw orders drop table. What happens to the C S V files in the bucket? Question three. You ran set managed on customers ext, and you want to go back. What command do you use, and for how long is it available? Pause the video and write down your three answers.

## 26 answer
Here's the explanation. Question one. The location clause. With no location, you get a managed table, in the default managed location. Question two. Only the metadata is removed. The files stay in storage, and you delete them yourself if you want them gone. Question three. Alter table, unset managed, within fourteen days. Databricks keeps the old data in the external location for that long.

## 27 close
Let's recap. Whoever manages the files decides what drop deletes. A managed table's files are managed by Unity Catalog, so a drop deletes them after the recovery period. An external table has a location you manage, so a drop removes only the metadata. Undrop recovers either one inside the recovery period. And set managed converts an external Delta table, with unset managed as your fourteen day way back. Free Edition covers the managed half. External tables and set managed need a paid workspace. Next time, in lesson seventeen, we cover grant, revoke, and deny. The notebook and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A sixteen folder. Thanks for watching Build and Teach.
