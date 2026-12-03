# A17 GRANT, REVOKE and DENY — narration script

Databricks Data Engineer Associate exam prep, Lesson A17. Exam guide Aug 2026, Section 7 Governance and Security (15%).

## 01 hook
Exam question. Contractors got select on a whole Unity Catalog schema, and they must lose that access. Which statement do you run?

## 02 welcome
Welcome to Build and Teach. Today we'll learn grant, revoke, and deny in Unity Catalog, and why one of them doesn't exist there.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson seventeen of our Databricks Data Engineer Associate series. It covers section seven, Governance and Security, which is fifteen percent of the exam. The objective says, configure access controls using the U I and SQL, by applying grant, revoke, and deny to users, groups, and service principals, at the right levels of the security hierarchy. Here's the Free Edition flag. Free Edition is built for one person. Steps that need a second user, a group, or a service principal are shown as code from the docs, and deny can't run there at all.

## 05 recap
A quick recap. In lesson sixteen, gold daily sales became a managed table. Today we decide who may read it, and who may write it. New to Databricks? The Foundations videos are linked in the description.

## 06 four
That objective hides four things. One, the principal. A user, a group, or a service principal, which is an identity for a job, not a person. Two, the securable level. Catalog, schema, or table. Three, the privilege. Select to read, modify to write, and use catalog and use schema to get in at all. Four, the statement. Grant, revoke, and where deny actually exists.

## 07 table
Here are the three statements. Grant gives a privilege to a principal. Revoke takes it back, and notice it says from, not to. Both work in Unity Catalog and in the legacy Hive metastore. Deny blocks a privilege, and beats any grant. But it only works in the Hive metastore catalog, under legacy table access control. The deny reference page opens with a warning. This function is not supported by Unity Catalog. The exam guide still names it, so you need to recognize it. In the legacy model, a deny wins over any grant, and a deny on a schema covers every object in it. To undo a deny, you revoke the same privilege. In Unity Catalog, a principal has a privilege only if it was granted, directly, through a group, or by inheritance. And you take it away with revoke. Don't mix this up with attribute based access control deny policies, a beta feature that uses governed tags. They are not the deny statement, and not how you stop an analyst reading a table.

## 08 three
To read a table in Unity Catalog, a principal needs all three of these. Use catalog on the parent catalog. Use schema on the parent schema. And select on the table, or on the schema or catalog through inheritance. Select alone is not enough. The usage privileges give no data by themselves, but nothing inside the container works without them. Even if a table owner grants select, the person can't read it unless the catalog and schema owners let them in. Writing works the same way. Modify lets a principal insert, update, and delete rows, and it also needs select, plus the two usage privileges. In Free Edition, workspace users already get use catalog on the workspace catalog.

## 09 inherit
Privileges inherit downward. A privilege on a catalog applies to all current and future schemas in it, and everything inside them. A privilege on a schema applies to all current and future tables, views, volumes, and functions in it. Metastore privileges don't inherit. Here's the trap for this lesson. Granting select on one table when the analysts need the whole schema. A table grant covers that table only. When the nightly job adds weekly sales next month, the analysts can't read it until someone grants it too. A schema grant covers the tables that exist now, and the ones created later. The same rule decides where a revoke goes. Revoke removes a grant that was made on that object. If select was granted on the gold schema, revoking it on one table doesn't remove the schema grant. The table still inherits it. So run show grants first, then revoke at the level where the grant was made.

## 10 scenario
Here's the scenario. The analysts group needs to read gold daily sales for the dashboard, and nothing in silver. Only the pipeline's service principal writes to silver and gold. And the data engineers group got modify on gold during development, which we now take back.

## 11 nb_setup
Now the notebook. Notebook cell one stops if a schema named gold already exists, so nothing of yours is touched. Then it creates the gold schema in the workspace catalog. Notebook cell two creates gold daily sales with three fictional rows. You created it, so you own it, and you can grant on it.

## 12 nb_show
Notebook cell three runs show grants on the table. It lists every privilege that affects the object, granted and inherited. The object type column tells you where each grant was made, the table, the schema, or the catalog. That's the column you need before any revoke. Owners aren't listed with all privileges, because ownership implies it.

## 13 nb_grant
Notebook cell four grants select on the table to the account users group, then shows that principal's grants. We expect a select row on the table. Then it revokes the privilege with revoke, from, and the row is gone. Names with spaces go in back ticks. In Free Edition you're the only user, so this proves the syntax, not what a second reader sees. If that group isn't accepted, use your own email.

## 14 nb_deny
Notebook cell five tries deny on the Unity Catalog table, inside a try block. We expect it to fail. The exact error text can vary, so the cell prints the start of it.

## 15 nb_inherit
Notebook cell six shows inheritance. It grants select on the gold schema, then creates a new table, weekly sales. Show grants on the new table lists select, with object type schema. The new table inherits the schema grant. Now the trap. We revoke select on the weekly sales table. It succeeds, because a revoke runs fine even if that privilege was never granted. But show grants still lists the schema row. The table still inherits it. Only the revoke on the schema removes it. Revoke where you granted.

## 16 paid_analysts
Now the steps that need more than one principal, as code from the docs. Grant use catalog on the workspace catalog, use schema on gold, and select on gold daily sales. If the analysts should read every gold table, including future ones, replace the last line with a schema grant. Grant to the group, not to each person, so team changes are membership changes.

## 17 paid_sp
The pipeline's service principal is referenced in SQL by its application I D, in back ticks. The I D here is a placeholder. It gets use catalog on the catalog, and on both silver and gold, use schema, select, modify, and create table. Modify on the schema covers every current and future table in it. And the creator of an object becomes its owner, so to hand the gold tables to a group, use alter table, owner to.

## 18 paid_revoke
Now take back write access from data engineers. Show grants tells us the modify grant sits on the schema, so we revoke it on the schema. There's no deny modify in Unity Catalog. You remove the grant, and revoke is safe to rerun.

## 19 ui
The objective also says the U I. In Catalog Explorer, select the catalog, schema, or table, open the Permissions tab, and click Grant. Pick a group or user and the privileges. To revoke, select the grant, click Revoke, and confirm. Who can grant or revoke? The object's owner, the owner of the parent catalog or schema, someone with manage on the object, or a metastore admin.

## 20 free
So what can you practice in Free Edition? Show grants, grant, and revoke on your own objects, and the Permissions tab. You may not be able to create the extra groups and service principal, and you can't sign in as a second analyst. Treat those steps as read and understand. And deny can't run at all, because Free Edition lists legacy features as not supported.

## 21 checklist
Here's the checklist. Run it before every grant or revoke. One, the principal. Prefer groups for people, and a service principal for pipelines and jobs. Two, the securable level. One table, or everything in the schema now and later? Grant at the lowest level that covers what they need. Three, the privilege. Read is select. Write is modify, plus select. Four, usage privileges. Did you also grant use catalog and use schema? Without them, select does nothing. Five, removing access. In Unity Catalog, revoke at the level where the grant was made. Deny only exists in the legacy Hive metastore. Six, verify. Run show grants on the table, the schema, and the catalog.

## 22 snippet
Here's your reusable snippet, the read only access pattern. Use catalog, use schema, and select on the gold schema, which covers future tables. Verify with show grants. To undo it, revoke select on the schema. Reuse it for any reporting group.

## 23 examq
Here's an original exam style question. Analysts must read every current and future gold table, nothing in silver, and change no data. Which option uses the fewest grants? A, grant select on each gold table. B, grant use catalog on the catalog, and use schema plus select on the gold schema. C, grant select on the whole catalog. Or D, grant all privileges on the gold schema. Pause and think.

## 24 examans
The answer is B. Use catalog and use schema let the group in, and select on the schema covers every current and future table in gold. A misses future tables, and leaves out the usage privileges, so the queries would fail. C has no usage privileges, and a catalog level select would also cover silver. D includes modify, so the analysts could change data.

## 25 challenge
Your practice challenge. Question one. An analyst has select on gold daily sales, but the query fails with a permission error. What's most likely missing? Question two. You granted use schema and select on the gold schema. Next week the pipeline creates weekly sales. Can the analysts read it? Question three. On a workspace that still uses legacy Hive metastore table access control, a user was denied select with deny. How do you undo it? Pause the video and write down your three answers.

## 26 answer
Here's the explanation. Question one. Use catalog on the workspace catalog, and use schema on gold. Reading needs all three privileges. Question two. Yes. A privilege on a schema applies to all current and future tables in it. Question three. Revoke select from the user. Revoke removes a granted or a denied privilege. A grant wouldn't help, because in the Hive metastore, a deny takes precedence over grants.

## 27 answer_hook
So, back to the opening question. The answer is C. Show grants said the select was granted on the gold schema, so you revoke it on the gold schema, from contractors. A fails, because deny is not supported by Unity Catalog. B runs, but the schema grant stays, so the contractors can still read gold. And dropping the group, D, is not how you remove a privilege.

## 28 trick
Here's the memory trick. Grant gives. Revoke takes back. Unity Catalog has no deny.

## 29 close
Let's recap. To read a table, a principal needs use catalog, use schema, and select. Grants flow down, so a schema grant covers current and future tables. In Unity Catalog, you remove access with revoke, at the level where it was granted. Deny only exists in the legacy Hive metastore. Next time, in lesson eighteen, we cover row filters and column masks. The notebook and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A seventeen folder. Thanks for watching Build and Teach.
