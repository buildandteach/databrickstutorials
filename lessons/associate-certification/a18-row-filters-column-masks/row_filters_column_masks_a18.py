# Databricks notebook source
# MAGIC %md
# MAGIC # Row filters and column masks in Unity Catalog
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A18 · Exam guide (Aug 2026) Section 7, Governance and Security (15%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered:
# MAGIC - Understand column-level masking and row-level security to restrict data visibility based on user groups.
# MAGIC
# MAGIC On the job: `workspace.gold.customers` (customer_id, name, email, region): analysts may read customers, but only the `email_readers` group sees real email addresses; everyone else sees `REDACTED`. `workspace.gold.orders` (order_id, customer_id, region, amount): `us_analysts` see US orders, `eu_analysts` see EU orders, `sales_admins` see every row.
# MAGIC
# MAGIC **Free Edition (single user):** row filters and column masks are not on the Free Edition unsupported-features list, and Free Edition runs serverless notebooks and a SQL warehouse, which are the compute types the docs list for these tables (checked Dec 4, 2026). This notebook was **not run** on Free Edition for the video. Free Edition has no account console, so you may not be able to create the account groups; cell 5 uses `current_user()` to show the allowed path for you. Steps that need a **second user or account groups** are in `paid_workspace_only.sql` and below, clearly labeled, not runnable cells.
# MAGIC
# MAGIC Safety: cell 1 creates `workspace.gold` only if it does not exist, and stops if `workspace.gold.customers` or `workspace.gold.orders` already exist. Functions are created with `CREATE FUNCTION` (no `OR REPLACE`), so the notebook never overwrites one of yours. Run the cleanup cell (cell 8) at the end.
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (Row filters and column masks, Nov 6; Manually apply row filters and column masks, Oct 8; ROW FILTER clause and Column mask clause, Sep 11; is_account_group_member, Nov 19; INFORMATION_SCHEMA.ROW_FILTERS / COLUMN_MASKS, Sep 11; checked Dec 4, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Row filter or column mask
# MAGIC | | Row filter | Column mask |
# MAGIC |---|---|---|
# MAGIC | Hides | Whole rows | The value in one column |
# MAGIC | Function returns | `BOOLEAN`. Rows where it returns `FALSE` or `NULL` are left out | A value of the column's type (or castable to it) |
# MAGIC | Attach with | `ALTER TABLE t SET ROW FILTER f ON (col, ...)` | `ALTER TABLE t ALTER COLUMN c SET MASK f` |
# MAGIC | How many | One row filter per table | One mask per column |
# MAGIC | Remove with | `ALTER TABLE t DROP ROW FILTER` | `ALTER TABLE t ALTER COLUMN c DROP MASK` |
# MAGIC
# MAGIC - Check groups with `is_account_group_member('group')` (account-level groups, direct or indirect). `is_member()` checks workspace-level groups only; the docs say to avoid it with Unity Catalog data.
# MAGIC - Filters and masks run with the definer's rights, except identity checks such as `is_account_group_member()` and `session_user()`, which run as the person querying. **The table owner is not exempt**: a table-level filter or mask has no exception list, so put the groups that need full access in the function.
# MAGIC - To attach: `EXECUTE` on the function plus `USE SCHEMA` and `USE CATALOG`. To add or remove on an existing table: the table owner, or `MANAGE` and `SELECT` on the table.
# MAGIC - Neither filters, masks nor dynamic views grant access: `USE CATALOG`, `USE SCHEMA` and `SELECT` still apply (Lesson A17).
# MAGIC
# MAGIC Memory trick: **Filter drops rows. Mask hides values.**

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: practice schema, guarded
# MAGIC Creates `workspace.gold` only if it does not exist; stops if `customers` or `orders` already exist there.

# COMMAND ----------

names = [r[0] for r in spark.sql(
    "SHOW SCHEMAS IN workspace").collect()]
made_gold = "gold" not in names
if made_gold:
    spark.sql("CREATE SCHEMA workspace.gold")
for t in ["customers", "orders"]:
    assert not spark.catalog.tableExists(
        f"workspace.gold.{t}"), f"gold.{t} exists"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: fictional customers and orders
# MAGIC You create both tables, so you own them.

# COMMAND ----------

spark.sql("""CREATE TABLE workspace.gold.customers (
  customer_id INT, name STRING,
  email STRING, region STRING)""")
spark.sql("""INSERT INTO workspace.gold.customers
  VALUES (1, 'Ana',   'ana@example.com',   'US'),
         (2, 'Ben',   'ben@example.com',   'EU'),
         (3, 'Chloe', 'chloe@example.com', 'US')""")

spark.sql("""CREATE TABLE workspace.gold.orders (
  order_id INT, customer_id INT,
  region STRING, amount DECIMAL(10,2))""")
spark.sql("""INSERT INTO workspace.gold.orders
  VALUES (101, 1, 'US',  64.50),
         (102, 2, 'EU',  43.00),
         (103, 3, 'US', 120.00),
         (104, 2, 'EU',  18.25)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: create and attach the column mask
# MAGIC The first parameter of a mask function receives the masked column's value. Expected (docs): all 3 customer rows, and every `email` shows `REDACTED`, because you are not in `email_readers`. That is the owner trap: you own the table, but the mask still applies to you.
# MAGIC
# MAGIC The mask is applied as soon as each row is fetched; predicates, joins and ordering run after it. So `WHERE email = 'ana@example.com'` finds nothing for a user outside `email_readers`.

# COMMAND ----------

spark.sql("""CREATE FUNCTION
    workspace.gold.email_mask(email STRING)
  RETURNS STRING
  RETURN CASE
    WHEN is_account_group_member('email_readers')
      THEN email ELSE 'REDACTED' END""")
spark.sql("""ALTER TABLE workspace.gold.customers
  ALTER COLUMN email SET MASK workspace.gold.email_mask""")
display(spark.sql("SELECT * FROM workspace.gold.customers"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: create and attach the row filter
# MAGIC Same function as the lesson's Step 2, created without `OR REPLACE`. `ON (region)` passes each row's `region` into the function. Expected (docs): **0 rows**. You own `orders`, but you are in none of `sales_admins`, `us_analysts` or `eu_analysts`, so the function returns `FALSE` for every row. (If your workspace has a group with one of these names and you are in it, you will see those rows.)

# COMMAND ----------

spark.sql("""CREATE FUNCTION
    workspace.gold.orders_region_filter(region STRING)
  RETURNS BOOLEAN
  RETURN is_account_group_member('sales_admins')
    OR (region = 'US'
        AND is_account_group_member('us_analysts'))
    OR (region = 'EU'
        AND is_account_group_member('eu_analysts'))""")

spark.sql("""ALTER TABLE workspace.gold.orders
  SET ROW FILTER workspace.gold.orders_region_filter
  ON (region)""")
display(spark.sql("SELECT * FROM workspace.gold.orders"))
# Expected (docs): 0 rows. You own orders,
# but you are in none of the three groups.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: Free Edition, let yourself in with current_user()
# MAGIC Free Edition has no account console, so you may not be able to create the account groups. This cell drops the row filter, creates a second filter that also lets your own sign-in see US rows, and attaches it. Expected (docs): orders 101 and 103 (the US rows). Note: the function body contains your sign-in email.

# COMMAND ----------

me = spark.sql("SELECT current_user()").first()[0]
spark.sql("ALTER TABLE workspace.gold.orders DROP ROW FILTER")
spark.sql(f"""CREATE FUNCTION
    workspace.gold.orders_us_or_me(region STRING)
  RETURNS BOOLEAN
  RETURN is_account_group_member('sales_admins')
    OR (region = 'US' AND current_user() = '{me}')""")
spark.sql("""ALTER TABLE workspace.gold.orders
  SET ROW FILTER workspace.gold.orders_us_or_me
  ON (region)""")
display(spark.sql("SELECT * FROM workspace.gold.orders"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: what is attached?
# MAGIC `information_schema.row_filters` and `information_schema.column_masks` (both Public Preview) list the filters and masks you can see. The table's **Overview** tab in Catalog Explorer shows them too. Expected: one row filter on `orders` (`orders_us_or_me`, `region`) and one mask on `customers.email` (`email_mask`).

# COMMAND ----------

display(spark.sql("""SELECT table_name, filter_name,
    filter_col_usage
  FROM workspace.information_schema.row_filters
  WHERE schema_name = 'gold'"""))
display(spark.sql("""SELECT table_name, column_name,
    mask_name
  FROM workspace.information_schema.column_masks
  WHERE schema_name = 'gold'"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: remove the filter and the mask
# MAGIC Always `DROP ROW FILTER` / `DROP MASK` **before** `DROP FUNCTION`; if you drop the function first, the table becomes inaccessible until you drop the orphaned reference. Expected (docs): all 4 orders and the real email addresses.

# COMMAND ----------

spark.sql("""ALTER TABLE workspace.gold.orders
  DROP ROW FILTER""")
spark.sql("""ALTER TABLE workspace.gold.customers
  ALTER COLUMN email DROP MASK""")
display(spark.sql("SELECT * FROM workspace.gold.orders"))
display(spark.sql("SELECT * FROM workspace.gold.customers"))
# Expected (docs): all 4 orders, real emails

# COMMAND ----------

# MAGIC %md
# MAGIC ## Paid workspace only: test as a second user
# MAGIC **PAID WORKSPACE ONLY (second principal + account groups).** Also in `paid_workspace_only.sql`.
# MAGIC ```sql
# MAGIC -- filters and masks never grant access: grant read first (Lesson A17)
# MAGIC GRANT USE CATALOG ON CATALOG workspace TO `us_analysts`;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO `us_analysts`;
# MAGIC GRANT SELECT      ON TABLE   workspace.gold.orders TO `us_analysts`;
# MAGIC -- sign in as a member of us_analysts (and nothing else), then:
# MAGIC SELECT region, count(*) FROM workspace.gold.orders GROUP BY region;  -- expected: only US
# MAGIC ```
# MAGIC
# MAGIC ## The same steps in the UI (Catalog Explorer)
# MAGIC 1. Click **Catalog** and open the table.
# MAGIC 2. On the **Overview** tab, under **Row filter**, click **Add filter**, pick the catalog, schema and function, map the table columns to the function's parameters, and click **Add**.
# MAGIC 3. For a mask, find the column on the same tab, click its **Mask** edit icon, pick the function, and click **Add**.
# MAGIC The function must already be registered in Unity Catalog.
# MAGIC
# MAGIC ## Filters and masks vs a dynamic view
# MAGIC A dynamic view hides rows with a `WHERE` or values with a `CASE` on `is_account_group_member()`. It is a second object: users query the view and must be kept off the base table. It can join and reshape data, and gets full query optimization, but the docs note limited auditing and no protection against probing attacks. Row filters and column masks live on the table itself, protect every query on it, and cannot be applied to a view.
# MAGIC
# MAGIC ## Rules from the docs
# MAGIC - Drop the filter or mask before its function.
# MAGIC - Match function parameter types to column types; with `spark.sql.ansi.enabled = false`, uncastable values silently become `NULL`.
# MAGIC - Compute: SQL warehouse, standard access mode, or dedicated access mode on Databricks Runtime 15.4 LTS and above.
# MAGIC - Time travel and deep or shallow clones are not supported on tables with table-level row filters or column masks.
# MAGIC - Many tables with the same rule: ABAC (attribute-based access control) policies, Lesson A19.
# MAGIC
# MAGIC ## The checklist: filter or mask?
# MAGIC 1. **Rows.** Should this person see only some records? Row filter that returns `BOOLEAN`.
# MAGIC 2. **Columns.** Every record, but not a sensitive value? Column mask on that column.
# MAGIC 3. **Who.** Which group sees everything? Put it in the function with `is_account_group_member()`, including owners or engineers who need to test.
# MAGIC 4. **Access first.** `USE CATALOG`, `USE SCHEMA`, `SELECT`. Filters and masks restrict; they never grant.
# MAGIC 5. **Scale.** Same rule across many tables? ABAC policies (Lesson A19).
# MAGIC 6. **Verify and clean up.** Query as each group, check the Overview tab, drop the filter or mask before its function.
# MAGIC
# MAGIC ## Reusable snippet: mask a sensitive string column
# MAGIC ```sql
# MAGIC CREATE OR REPLACE FUNCTION workspace.gold.email_mask(email STRING)
# MAGIC RETURNS STRING
# MAGIC RETURN CASE WHEN is_account_group_member('email_readers')
# MAGIC             THEN email ELSE 'REDACTED' END;
# MAGIC
# MAGIC ALTER TABLE workspace.gold.customers
# MAGIC   ALTER COLUMN email SET MASK workspace.gold.email_mask;
# MAGIC
# MAGIC -- Undo, in this order
# MAGIC ALTER TABLE workspace.gold.customers ALTER COLUMN email DROP MASK;
# MAGIC DROP FUNCTION workspace.gold.email_mask;
# MAGIC ```
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC A data engineer owns `workspace.gold.orders`. They attach a row filter with this function, and they are not a member of `sales_admins`:
# MAGIC ```sql
# MAGIC CREATE FUNCTION workspace.gold.eu_only(region STRING)
# MAGIC RETURNS BOOLEAN
# MAGIC RETURN is_account_group_member('sales_admins') OR region = 'EU';
# MAGIC ```
# MAGIC They run `SELECT * FROM workspace.gold.orders`. What do they get?
# MAGIC - A) Every row, because table owners bypass row filters
# MAGIC - B) Only the rows where `region = 'EU'`
# MAGIC - C) An error, because the owner must be listed in the function
# MAGIC - D) No rows until they are granted `EXECUTE` on the function
# MAGIC
# MAGIC Answer: **B.** A table-level row filter applies to every query on the table, including the owner's, and the identity check runs as the person querying. A is the trap: ownership lets you change or drop the filter, but it does not exempt you from it.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Analysts should see every customer row, but only `email_readers` should see real email addresses. Row filter or column mask?
# MAGIC 2. Which statement attaches a mask to the `email` column of `workspace.gold.customers`?
# MAGIC 3. You want to delete the function that is attached as the row filter on `workspace.gold.orders`. What do you run first?
# MAGIC
# MAGIC Solution: 1) A column mask on `customers.email` that checks `email_readers`; every row stays. 2) `ALTER TABLE workspace.gold.customers ALTER COLUMN email SET MASK workspace.gold.email_mask`. 3) `ALTER TABLE workspace.gold.orders DROP ROW FILTER`, then `DROP FUNCTION`; otherwise the table becomes inaccessible until the orphaned reference is dropped.
# MAGIC
# MAGIC Previous lesson: A17 https://youtu.be/dlLJuOrZ3Hs. Next lesson (A19): ABAC policies.
# MAGIC
# MAGIC ## Cell 8: cleanup
# MAGIC Drops the two tables first (which removes any filter or mask on them), then the three functions, and the `gold` schema only if cell 1 created it.

# COMMAND ----------

for t in ["orders", "customers"]:
    spark.sql(f"DROP TABLE IF EXISTS workspace.gold.{t}")
for f in ["email_mask", "orders_region_filter",
          "orders_us_or_me"]:
    spark.sql(
        f"DROP FUNCTION IF EXISTS workspace.gold.{f}")
if globals().get("made_gold", False):
    spark.sql("DROP SCHEMA workspace.gold")
