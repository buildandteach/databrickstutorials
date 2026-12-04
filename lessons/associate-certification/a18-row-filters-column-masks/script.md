# A18 Row filters and column masks — narration script

Databricks Data Engineer Associate exam prep, Lesson A18. Exam guide Aug 2026, Section 7 Governance and Security (15%).

## 01 hook
Exam question. A teammate puts a column mask on region that hides it from everyone outside sales admins. Do the U S analysts now see only U S orders?

## 02 welcome
Welcome to Build and Teach. Today we'll learn row filters and column masks in Unity Catalog, and what the table owner actually sees.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson eighteen of our Databricks Data Engineer Associate series. It covers section seven, Governance and Security, which is fifteen percent of the exam. The objective says, understand column level masking and row level security, to restrict data visibility based on user groups. Here's the Free Edition flag. Row filters and column masks are not on the Free Edition unsupported features list. But I haven't run this lesson live there, so the outputs I show are what the docs say to expect. Testing as a second user, or a real group, needs a paid workspace, and I'll flag those steps.

## 05 recap
In lesson seventeen, grant and revoke decided who can read a table at all. Today we go one level finer. Which rows a reader gets back, and which values they see. New to Databricks? The Foundations videos are linked in the description.

## 06 diff
Here's the one table difference. A row filter hides whole rows. It's a SQL user defined function that returns true or false for each row, and rows where it returns false or null are left out. You attach it with alter table, set row filter, on, and the columns to pass in. One row filter per table. A column mask hides a value. It's a function that takes the column value, and returns either the real value or a masked one, of the same type. You attach it with alter table, alter column, set mask. One mask per column, and every row still comes back.

## 07 trap
And that's the trap. If the requirement says a reader must not see certain records, like other regions or other accounts, you need a row filter. If they can see the record, but not a sensitive value in it, like an email, you need a column mask. A mask on region does not shrink the result. And a row filter can't hide the email of a row it lets through.

## 08 scenario
Here's the work scenario, with the retail data from earlier lessons. Gold customers has customer I D, name, email, and region. Analysts may read customers, but only the email readers group sees real addresses. Everyone else sees redacted. Gold orders has order I D, customer I D, region, and amount. U S analysts see U S orders, E U analysts see E U orders, and sales admins see everything.

## 09 mask
Step one, the mask. A column mask is a SQL function whose first parameter receives the column value. If the user is in email readers, return the email. Otherwise return redacted. Then alter table customers, alter column email, set mask, and the function name. Now every reader still gets every customer row. One detail. The mask is applied as soon as each row is fetched, and predicates, joins, and ordering run after it. So for someone outside email readers, a where clause on a real email address compares against redacted, and finds nothing.

## 10 filter
Step two, the row filter. This function returns a boolean. Sales admins get true for every row. Otherwise the row's region must match the reader's group. The on region clause passes the table's region column into the function's parameter, for each row. A member of U S analysts now gets only the U S rows. A row with a null region makes the function return null or false for analysts, so it's left out too. You can also attach both at create table time.

## 11 who
Who can attach them? You need execute on the function, plus use schema and use catalog on its parents. To add or remove one on an existing table, you must be the table owner, or have both manage and select on the table. In Catalog Explorer, the table's Overview tab has a row filter section with Add filter, and each column has a mask edit icon.

## 12 groups
Inside the function, check groups with is account group member. It returns true if the person running the query is a direct or indirect member of that group, at the account level. The older is member function checks workspace level groups only, and the docs say to avoid it with Unity Catalog data.

## 13 owner
Now the trap the exam loves. The functions run with the definer's rights, except identity checks like is account group member and session user, which run as the person querying. And a table level filter or mask has no exception list. Nothing in the docs exempts the owner. Every query, including the owner's, gets whatever the function returns for that user. So if you own orders, but you're not in sales admins, U S analysts, or E U analysts, your own select returns zero rows. And if you're not in email readers, you see redacted. The fix is to put the right group in the function, not to expect ownership to bypass it. Ownership lets you change or drop the filter. It doesn't exempt you from it. When owners must not be able to remove a rule, Databricks points to attribute based access control policies, which table owners can't override. That's lesson nineteen.

## 14 view
How is this different from a separate filtered view? Before row filters and column masks, the usual answer was a dynamic view. A view whose SQL hides rows with a where clause, or hides values with a case on is account group member. Three differences. First, where the rule lives. A filter or mask is attached to the table, so every query on it is protected, with no new object. A dynamic view is a second object, and you have to keep readers off the base table. Second, what it can do. A view can join tables and reshape data, and you can't put row filters or column masks on a view. Third, the trade offs in the docs. Dynamic views get full query optimization, but have limited auditing, and don't protect against probing attacks. Neither approach grants access. Readers still need use catalog, use schema, and select.

## 15 rules
Four rules that show up in practice. Drop in the right order. Run drop row filter, or drop mask, before drop function, or the table becomes inaccessible until you drop the orphaned reference. Match the types. A mismatch causes an implicit cast, and with ansi mode off, values that can't be cast silently become null. Compute. Reading a protected table needs a SQL warehouse, standard access mode, or dedicated access mode on runtime fifteen point four and above. And time travel and clones are not supported on tables with table level filters or masks.

## 16 nb_setup
Now the notebook. Cell one checks the workspace catalog. It creates the gold schema only if it doesn't exist, and stops if customers or orders already exist there, so nothing of yours is touched. Cell two creates the customers table with three fictional rows. And four fictional orders, across U S and E U.

## 17 nb_mask
Cell three creates the email mask, attaches it, and selects from customers. Expected from the docs, all three rows, with every email showing redacted. That's the owner trap in action. You own the table, but you're not in email readers.

## 18 nb_filter
Cell four creates the region filter. It's the same function as before, without or replace, so it never overwrites one of yours. Then it attaches the filter on the region column, and queries orders. Expected, zero rows. You own orders, but you're in none of the three groups.

## 19 nb_me
Free Edition has no account console, so you may not be able to create these account groups. Cell five shows the allowed path another way. It reads your sign in with current user, drops the old filter, and attaches a filter that lets you see the U S rows. Expected, orders one hundred one and one hundred three.

## 20 nb_inspect
Cell six lists what's attached, from the information schema views for row filters and column masks, which are in public preview. Cell seven removes both. Drop row filter on orders, and drop mask on the email column. Query again, and you get all four orders and the real emails. The cleanup cell drops the tables first, then the functions, and the schema only if the notebook created it.

## 21 paid
Paid workspace only. To really watch a filter work, sign in as a second user who is in U S analysts, and query orders. That needs a second principal and account groups, so it's in a separate paid workspace only SQL file, clearly labeled.

## 22 checklist
Here's the practical takeaway, a checklist for each table. Rows. Should this person see only some records? Use a row filter. Columns. Every record, but not a sensitive value? Use a column mask. Who. Which group sees everything? Put it in the function, and include the owners or engineers who need to test. Access first. Filters and masks restrict. They never grant. Scale. The same rule across many tables points to attribute based access control policies. And verify and clean up. Query as each group, and drop the filter or mask before its function.

## 23 snippet
The reusable snippet is the email mask. Change the names, and attach it to any sensitive string column. To undo it, drop the mask first, then the function.

## 24 examq
One more exam style question. A data engineer owns gold orders, and attaches a row filter. The function returns true if the user is in sales admins, or the region is E U. They are not in sales admins. What does their select star return? Every row, only the E U rows, an error, or no rows until they get execute?

## 25 examans
The answer is B, only the E U rows. A table level row filter applies to every query on the table, including the owner's, and the identity check runs as the person querying. A is the trap. Ownership lets you change or drop the filter, but it doesn't exempt you from it.

## 26 challenge
Your practice challenge. Question one. Analysts should see every customer row, but only email readers see real emails. Row filter or column mask? Question two. Which statement attaches a mask to the email column of customers? Question three. You want to delete the function attached as the row filter on orders. What do you run first? Pause the video and write down your three answers.

## 27 answer
Here's the explanation. Question one, a column mask on email that checks email readers. All rows stay, and only one value is sensitive. Question two, alter table customers, alter column email, set mask, and the function. Set row filter would remove rows instead. Question three, alter table orders, drop row filter. If you drop the function first, the table becomes inaccessible until you drop the orphaned reference.

## 28 answer_hook
So, back to the opening question. The answer is B. The analysts still see every order, with the region showing hidden. A column mask changes the value in one column, and never removes rows. To show only U S orders, attach a row filter on region that checks the U S analysts group.

## 29 trick
Here's the memory trick. Filter drops rows. Mask hides values.

## 30 close
Let's recap. A row filter returns a boolean and drops rows. A column mask returns a value and hides it. Check groups with is account group member, and remember, the owner is not exempt. Filters and masks live on the table, while a dynamic view is a separate object. Next time, in lesson nineteen, we cover attribute based access control policies. The notebook and the cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A eighteen folder. Thanks for watching Build and Teach.
