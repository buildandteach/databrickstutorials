# A19 Attribute-based access control (ABAC) policies — narration script

Databricks Data Engineer Associate exam prep, Lesson A19. Exam guide Aug 2026, Section 7 Governance and Security (15%).

## 01 hook
Exam question. A new table is tagged P I I email, but its email column isn't. Does the schema mask policy hide the emails?

## 02 welcome
Welcome to Build and Teach. Today we'll learn attribute based access control, or ay-back, policies in Unity Catalog. You tag the data once, and write one rule for every table.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson nineteen of our Databricks Data Engineer Associate series, in section seven, Governance and Security, fifteen percent of the exam. The objective says, understand Unity Catalog ay-back policies to centrally control row level filtering and column masking for sensitive data. Free Edition flag. ay-back isn't on the Free Edition unsupported list, but the docs don't confirm it works there, and I haven't run this live. So every output I show is expected from the docs.

## 05 recap
In lesson eighteen, we attached a row filter and a column mask one table at a time. Today we keep the same functions, but attach them once, for the whole schema. The Foundations videos are linked in the description.

## 06 diff
So what does ay-back add? Both use the same kind of SQL user defined function, or U D F. A table level mask is attached with alter table, to one named column. Every new table needs its own setup, and the owner can remove it. An ay-back policy is attached with create policy, to a catalog, schema, or table. It finds targets by governed tags, so it covers every matching table in scope, including new ones once tagged. And a table owner can't remove a policy set above the table.

## 07 trap
Here's the likely exam question. When do you choose ay-back? When the same kind of data sits in many tables, with new ones coming, and when owners must not be able to remove the rule. Writing one table rules, table after table, is the trap. A table level rule is still fine for logic that fits one table, or when owners manage their own rule. And neither one grants access.

## 08 status
Status first. Row filter and column mask policies, and governed tags, are generally available, since May twenty twenty six. Deny policies, metastore level policies, policies on views, and identity attributes are in Beta. For compute, you need serverless, or standard or dedicated compute on runtime sixteen point four and above. Older runtimes can't read ay-back secured tables at all.

## 09 scenario
The work scenario uses lesson eighteen's retail data. Gold orders and gold customers both have a region column. U S analysts see U S rows, E U analysts see E U rows, and sales admins see everything. Only email readers see real emails. This time the region rule covers both tables, and any future gold table with a region column. One row filter policy and one column mask policy, however many tables there are.

## 10 tags
Step one, the governed tags. A governed tag is an account level tag, with a fixed list of allowed values. P I I equals email, and geo equals region. Create them in Catalog Explorer, under Govern, Governed Tags, or in SQL, which needs Databricks SQL or runtime eighteen point one and above. Step two, tag the columns. Region on both tables gets geo equals region, and the email column gets P I I equals email. You need assign on the tag, plus apply tag on the table. Tagging is a security boundary. Whoever can change a tag changes which policies apply.

## 11 policies
Step three. First, drop the lesson eighteen table level filter and mask, but keep the functions. If a table level rule and a policy resolve to different functions for the same user, the query fails. Now the row filter policy. Create policy gold region filter, on schema workspace gold, row filter with the orders region filter function, to account users, for tables. Match columns finds any column tagged geo equals region, and using columns passes it to the function. The column mask policy looks the same. Column mask with the email mask function, match columns tagged P I I equals email, and on column, so that column gets masked. No except clause is needed, because the functions already let the right groups through.

## 12 anatomy
Read any policy clause by clause. On is the scope. To and except say who it applies to, and who's exempt. When is optional, and picks tables. Match columns picks columns by tag, and a table with no matching column is left alone.

## 13 check
Step four, check what applies. Show policies lists the policies attached to the schema. Show effective policies on a table also lists the ones inherited from above. Describe policy shows one policy. Expected, from the docs. A U S analyst gets only U S rows from both tables, with redacted emails. And when gold returns arrives next month, tag its region column, and the same filter covers it.

## 14 inherit
Now scope and inheritance, which the exam can test. A catalog policy covers all its tables, a schema policy covers that schema, and Databricks recommends the highest level that makes sense. Tags on a catalog or schema are inherited by the tables below. But columns never inherit. So when has tag matches tables, and sees inherited tags. Match columns matches columns, and sees only tags set directly on the column.

## 15 who
Who can create a policy? You need manage on the object it's attached to, or ownership of it, plus execute on the function. And here's the key difference from lesson eighteen. A table owner can't override, modify, or remove a policy set on the schema or catalog above.

## 16 rules
Five rules from the docs. One. For each user, one distinct row filter per table, and one distinct mask per column. Two different functions means an error. Two. ay-back fails closed. Old runtimes and clones are blocked for anyone the policy applies to. Three. Pipelines refresh as the pipeline owner, so add that identity to except. Four. Deleting a governed tag a policy uses breaks every query in its scope. Five. Quotas, a hundred policies per catalog or schema, fifty per table, and twenty principals per policy.

## 17 deny
Now, deny. In lesson seventeen, the deny statement belonged to the legacy Hive metastore, not Unity Catalog. Unity Catalog has a different feature with a similar name, ay-back deny policies, in Beta. A deny policy uses governed tags to deny one privilege, manage access control, the right to grant, revoke, change ownership, and manage policies. It beats any grant, even ownership, and metastore admins are always exempt. Creating one with SQL needs runtime eighteen L T S or above, so I treat it as paid workspace only, and it's not in the notebook. For the exam, the deny statement is legacy Hive metastore. A deny policy is a Unity Catalog ay-back policy.

## 18 free
In Free Edition, expected from the docs, you can try the tags, the column tags, both policies, and show effective policies. You'll be filtered too, since you're not in the groups. With no account console and a single user, account groups, a second user, deny policies, metastore policies, and identity attributes are paid workspace only.

## 19 nb_setup
Now the notebook. Cell one creates the gold schema only if it's missing, and stops if customers or orders already exist, so nothing of yours is touched. Cell two creates two fictional customers and two fictional orders. Cell three recreates the lesson eighteen email mask, without or replace, so it never overwrites yours. And the region filter function. No alter table this time. The policies will attach them.

## 20 nb_tags
Cell four creates the two governed tags inside a try. If one already exists, it prints the error, and it remembers which tags it made, for cleanup. If your compute doesn't support the SQL, use Catalog Explorer. Cell five tags the three columns, and lists them from the information schema column tags view. Expected, three column tags.

## 21 nb_pol
Cell six creates the region filter policy on the schema. The tags find the columns. Then the email mask policy, on the same schema. Cell seven shows the effective policies on customers, then queries both tables. Expected, two policies, then zero rows from each table. You're in none of the groups, so the region filter removes every row.

## 22 nb_me
Cell eight reads your sign in with current user, and replaces the region filter policy with you in the except clause. Expected, both customers come back, but the email mask still applies, so emails show redacted. The cleanup cell drops the policies first, then the tables and functions, then only the tags and the schema the notebook created. Never delete a tag while a policy still uses it.

## 23 paid
Paid workspace only. To watch the policies work, create the account groups, add a test user to U S analysts, grant read access, and sign in as that user.

## 24 checklist
Here's the practical takeaway, a seven point checklist. Tag. Same kind of data in more than one table? Create a governed tag, and tag the columns directly. Scope. Attach the policy at the highest level where the rule is always true. Inheritance. Use when to pick tables, and remember columns never inherit. Who. Restricted people in to, trusted ones and pipeline owners in except. Ownership. Owners must not remove it? Choose ay-back. Conflicts and compute. Drop old table level rules. And verify.

## 25 snippet
The reusable snippet is the email mask as a schema policy. Create the tag, tag the column, create the policy. From then on, tagging another email column is the only step.

## 26 examq
One more exam style question. Forty gold tables have an email column, new ones arrive weekly, and owners can remove their own masks. You need one rule for all of them that owners can't remove. A mask per table, a dynamic view per table, a schema mask policy on P I I email, or deny select?

## 27 examans
The answer is C. A column mask policy on the schema covers every matching table, including new ones once they're tagged, and table owners can't remove it. A works, but one table at a time, and owners can drop it. B adds objects to maintain. And D, the deny statement, is legacy Hive metastore, not Unity Catalog.

## 28 challenge
Your practice challenge. Question one. Besides execute on the function, which privilege lets you create a policy on the gold schema? Question two. A catalog mask policy matches P I I email. Next month, a new schema and table with a tagged email column appear. What happens? Question three. A table level mask and a policy mask the same column with different functions. What happens? Pause the video, and write down your answers.

## 29 answer
Here's the explanation. Question one, manage on the schema, or ownership of it. Apply tag and use schema aren't enough. Question two, it's masked automatically, because a catalog policy covers every matching table in its scope. Question three, an error. Only one distinct mask can resolve per column for a user, so Databricks blocks the query.

## 30 answer_hook
Back to the opening question. The answer is B, the real emails. Match columns checks only tags set directly on a column, and columns never inherit table tags. A is the trap. The fix is to tag the email column itself, and the existing policy covers the table, with no new policy.

## 31 trick
Here's the memory trick. Tag the data, write the rule once. Tables inherit tags. Columns never do.

## 32 close
Let's recap. Governed tags describe the data, and one schema policy covers every matching table. Match columns sees only direct column tags. Creating a policy needs manage or ownership, and owners can't remove it. A deny policy is not the deny statement. Next time, in lesson twenty, we start Git folders and Declarative Automation Bundles, part one. The notebook and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A nineteen folder. Thanks for watching Build and Teach.
