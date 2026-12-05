# Databricks notebook source
# MAGIC %md
# MAGIC # Attribute-based access control (ABAC) policies and governed tags in Unity Catalog
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A19 · Exam guide (Aug 2026) Section 7, Governance and Security (15%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered:
# MAGIC - Understand Unity Catalog ABAC (attribute-based access control) policies to centrally control row-level filtering and column masking for sensitive data.
# MAGIC
# MAGIC On the job: the same retail data as Lesson A18. `workspace.gold.orders` and `workspace.gold.customers` both have a `region` column; `us_analysts` see US rows, `eu_analysts` see EU rows, `sales_admins` see every row. Only `email_readers` see real email addresses; everyone else sees `REDACTED`. Instead of one filter and one mask per table (A18), you tag the columns with **governed tags** (`geo = region`, `pii = email`) and write **two schema-level policies** that cover every matching table, including future ones.
# MAGIC
# MAGIC Memory trick: **Tag the data, write the rule once. Tables inherit tags; columns never do.**
# MAGIC
# MAGIC **Free Edition status (unconfirmed):** ABAC policies and governed tags are not on the Free Edition unsupported-features list, and Free Edition runs on serverless compute, which meets the ABAC compute requirement. The docs do not say outright that ABAC works on Free Edition, and this notebook was **not run** on Free Edition (or anywhere) for the video. `CREATE GOVERNED TAG` applies to Databricks SQL and Databricks Runtime 18.1 and above; if cell 4 fails on your compute, create the two tags in Catalog Explorer (**Catalog** > **Govern** > **Governed Tags**) and continue. Free Edition has no account console and a single user, so the account groups in this scenario may not exist; cell 8 uses `current_user()` to show the exempt path for you.
# MAGIC
# MAGIC **PAID WORKSPACE ONLY** (not runnable cells; see `paid_workspace_only.sql`): creating account groups and testing as a second user, ABAC DENY policies (Beta), metastore-level policies (Beta), and identity attributes (Beta, enabled from the account console Previews page).
# MAGIC
# MAGIC Safety: cell 1 creates `workspace.gold` only if it does not exist, and stops if `workspace.gold.customers` or `workspace.gold.orders` already exist. Functions and policies are created without `OR REPLACE` (except cell 8, which replaces the policy this notebook created). Cell 4 only records governed tags it actually created, and cell 9 drops only those. Run the cleanup cell (cell 9) at the end.
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (Attribute-based access control in Unity Catalog, Core concepts, Create and manage row filter and column mask policies, Requirements, quotas, and limitations, CREATE POLICY, ABAC DENY policies (Beta) (all Nov 30, 2026); SHOW POLICIES (Nov 30); DROP POLICY (Oct 29); When to use ABAC vs table-level row filters and column masks (Sep 24); Tutorial: Configure ABAC (Oct 22); Governed tags (Nov 17); Create and manage governed tags (Sep 11); CREATE GOVERNED TAG and DROP GOVERNED TAG (Sep 11); Free Edition limitations (Nov 16); checked Dec 5, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Table-level rules (A18) vs ABAC policies (A19)
# MAGIC | | Table-level filter or mask (A18) | ABAC policy (A19) |
# MAGIC |---|---|---|
# MAGIC | Attach with | `ALTER TABLE ... SET ROW FILTER` / `ALTER COLUMN ... SET MASK` | `CREATE POLICY ... ON CATALOG / SCHEMA / TABLE` |
# MAGIC | Covers | One table (one column for a mask) | Every matching table in the scope |
# MAGIC | Finds targets by | The table and column you name | Governed tags, with `has_tag()` / `has_tag_value()` |
# MAGIC | New tables | Set up one by one | Covered automatically once tagged |
# MAGIC | Who it applies to | Logic inside the user-defined function (UDF) only | `TO` and `EXCEPT`, plus logic in the UDF |
# MAGIC | Can the table owner remove it? | Yes | No, if the policy is set at a higher level |
# MAGIC | Inspect with | `information_schema.row_filters` / `column_masks` | `SHOW POLICIES`, `SHOW EFFECTIVE POLICIES`, `DESCRIBE POLICY` |
# MAGIC
# MAGIC - **Choose ABAC** when the same kind of data sits in many tables (now or later) and table owners must not be able to remove the rule. A table-level filter or mask is fine for logic that fits one table, or when owners should manage their own rule.
# MAGIC - Neither grants access: `USE CATALOG`, `USE SCHEMA` and `SELECT` still apply (Lesson A17).
# MAGIC - Status: row filter and column mask policies and governed tags are generally available (Databricks announcement May 13, 2026). Beta: DENY policies, metastore-level policies, policies on views, identity and context attributes.
# MAGIC - Compute: serverless, standard compute on Databricks Runtime 16.4+, or dedicated compute on 16.4+ with fine-grained access control filtering. Older runtimes cannot read ABAC-secured tables.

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
# MAGIC You create both tables, so you own them. Both have a `region` column.

# COMMAND ----------

spark.sql("""CREATE TABLE workspace.gold.customers
  (customer_id INT, name STRING,
   email STRING, region STRING)""")
spark.sql("""INSERT INTO workspace.gold.customers
  VALUES (1, 'Ana', 'ana@example.com', 'US'),
         (2, 'Ben', 'ben@example.com', 'EU')""")
spark.sql("""CREATE TABLE workspace.gold.orders
  (order_id INT, customer_id INT,
   region STRING, amount DECIMAL(10,2))""")
spark.sql("""INSERT INTO workspace.gold.orders
  VALUES (101, 1, 'US', 64.50), (102, 2, 'EU', 43.00)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: the two Lesson A18 functions
# MAGIC Same functions as A18, created without `OR REPLACE`. This time there is **no** `ALTER TABLE ... SET MASK` / `SET ROW FILTER`: the policies attach them. (If you still have A18's table-level filter or mask on these tables, drop them first: a table-level rule and a policy that resolve to different functions for the same user make the query fail.)

# COMMAND ----------

spark.sql("""CREATE FUNCTION
    workspace.gold.email_mask(email STRING)
  RETURNS STRING
  RETURN CASE
    WHEN is_account_group_member('email_readers')
      THEN email ELSE 'REDACTED' END""")

spark.sql("""CREATE FUNCTION
    workspace.gold.orders_region_filter(region STRING)
  RETURNS BOOLEAN
  RETURN is_account_group_member('sales_admins')
    OR (region = 'US'
        AND is_account_group_member('us_analysts'))
    OR (region = 'EU'
        AND is_account_group_member('eu_analysts'))""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: governed tags, guarded
# MAGIC Governed tags are account-level tags with a fixed list of allowed values. Creating one needs the account-level governed tag `CREATE` permission (account admins and workspace admins have it by default). If a tag with the same key already exists, Databricks returns `ALREADY_EXISTS`: reuse it only if it allows the value (`email` for `pii`, `region` for `geo`), and the cell will not drop it at cleanup. If the statement is not supported on your compute, create the tags in Catalog Explorer instead (**Catalog** > **Govern** > **Governed Tags** > **Create governed tag**).

# COMMAND ----------

made_tags = []
for tag, val in [("pii", "email"), ("geo", "region")]:
    try:
        spark.sql(f"CREATE GOVERNED TAG {tag} "
                  f"VALUES ('{val}')")
        made_tags.append(tag)
    except Exception as e:
        print(tag, "not created:", str(e)[:120])
print("created:", made_tags)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: tag the columns
# MAGIC Assigning a governed tag needs `ASSIGN` on that tag, plus `APPLY TAG` on the table (or ownership) with `USE SCHEMA` and `USE CATALOG`. If you created the tag you get `MANAGE` on it; if the assignment is refused, grant yourself `ASSIGN` on the tag from its permissions in Catalog Explorer (unconfirmed for Free Edition). The docs say a tag change can take a few minutes to take effect. Expected: three column tags (`orders.region`, `customers.region` = `geo`/`region`; `customers.email` = `pii`/`email`).
# MAGIC
# MAGIC Tags on a catalog or schema are inherited by tables, but **columns never inherit**: tag the column itself.

# COMMAND ----------

for t, c, tag, v in [
        ("orders", "region", "geo", "region"),
        ("customers", "region", "geo", "region"),
        ("customers", "email", "pii", "email")]:
    spark.sql(f"""ALTER TABLE workspace.gold.{t}
      ALTER COLUMN {c} SET TAGS ('{tag}' = '{v}')""")
display(spark.sql("""SELECT table_name, column_name,
    tag_name, tag_value
  FROM workspace.information_schema.column_tags
  WHERE schema_name = 'gold'"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: two schema-level policies
# MAGIC `MATCH COLUMNS` finds columns by their direct tags; `USING COLUMNS (rgn)` passes the matched column to the row filter function; `ON COLUMN em` says which column the mask replaces. There is no `WHEN` clause, so the policies consider every table in `workspace.gold`; a table with no matching column is left alone. Creating a policy needs `MANAGE` on the schema (or ownership) plus `EXECUTE` on the function. You created the schema or own it, so this should pass (unconfirmed on Free Edition). Caution: if `workspace.gold` already held other tables, any of their columns that carry `geo = region` or `pii = email` are filtered or masked too until cell 9 drops the policies.

# COMMAND ----------

spark.sql("""CREATE POLICY gold_region_filter
  ON SCHEMA workspace.gold
  ROW FILTER workspace.gold.orders_region_filter
  TO `account users` FOR TABLES
  MATCH COLUMNS has_tag_value('geo', 'region')
    AS rgn
  USING COLUMNS (rgn)""")

spark.sql("""CREATE POLICY gold_email_mask
  ON SCHEMA workspace.gold
  COLUMN MASK workspace.gold.email_mask
  TO `account users` FOR TABLES
  MATCH COLUMNS has_tag_value('pii', 'email')
    AS em
  ON COLUMN em""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: inspect, then query
# MAGIC `SHOW EFFECTIVE POLICIES` also lists policies inherited from parent scopes. Expected (docs): the two policies, then **0 rows** from both tables. You are in `account users` but in none of `sales_admins`, `us_analysts`, `eu_analysts`, so the region filter returns `FALSE` for every row on **both** tables. (If your workspace has a group with one of these names and you are in it, you will see those rows.)

# COMMAND ----------

display(spark.sql("""SHOW EFFECTIVE POLICIES
  ON TABLE workspace.gold.customers"""))
display(spark.sql(
    "SELECT * FROM workspace.gold.orders"))
display(spark.sql(
    "SELECT * FROM workspace.gold.customers"))
# Expected (docs): 2 policies listed, then
# 0 rows from each table. You are in
# account users, but in none of the groups.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: Free Edition, exempt yourself with EXCEPT
# MAGIC Replaces the region filter policy with your own sign-in in `EXCEPT`. Expected (docs): both customers come back, but `email` still shows `REDACTED`, because the email mask policy still applies to you. Note: the policy now contains your sign-in email.
# MAGIC
# MAGIC To see real emails too, you would add yourself to `EXCEPT` on `gold_email_mask` the same way.

# COMMAND ----------

me = spark.sql("SELECT current_user()").first()[0]
spark.sql(f"""CREATE OR REPLACE POLICY
    gold_region_filter
  ON SCHEMA workspace.gold
  ROW FILTER workspace.gold.orders_region_filter
  TO `account users` EXCEPT `{me}` FOR TABLES
  MATCH COLUMNS has_tag_value('geo', 'region') AS rgn
  USING COLUMNS (rgn)""")
display(spark.sql("SELECT * FROM workspace.gold.customers"))

# COMMAND ----------

# MAGIC %md
# MAGIC ## Paid workspace only
# MAGIC **PAID WORKSPACE ONLY.** Also in `paid_workspace_only.sql` (not run):
# MAGIC - Create the account groups (`us_analysts`, `eu_analysts`, `sales_admins`, `email_readers`) in the account console, add a test user, grant `USE CATALOG`, `USE SCHEMA`, `SELECT`, and sign in as that user. Expected: only US rows from both tables, `REDACTED` emails.
# MAGIC - **ABAC DENY policies (Beta)** deny `MANAGE ACCESS CONTROL` on tagged objects; creating one with SQL needs Databricks Runtime 18 LTS or above. Not the legacy Hive metastore `DENY` statement from Lesson A17.
# MAGIC - Metastore-level policies (Beta) need a metastore admin and, in SQL, Databricks Runtime 19 or above. Identity attributes (Beta) need the account console Previews page.
# MAGIC
# MAGIC ## The same steps in the UI (Catalog Explorer)
# MAGIC 1. **Catalog** > **Govern** > **Governed Tags** > **Create governed tag**: key `pii`, allowed value `email`; key `geo`, allowed value `region`.
# MAGIC 2. Open each table, and add the tag on the column.
# MAGIC 3. Open the `gold` schema, click the **Policies** tab, then **New policy**. Choose **Row filter** or **Column mask**, the principals, the function, and the tagged columns.
# MAGIC
# MAGIC ## DENY policies (Beta) vs the DENY statement
# MAGIC | | `DENY` statement (A17) | ABAC DENY policy (Beta) |
# MAGIC |---|---|---|
# MAGIC | Where | Legacy Hive metastore table access control | Unity Catalog ABAC |
# MAGIC | Targets | One object you name | Objects matched by governed tags, inherited downward |
# MAGIC | Privilege | Hive metastore privileges | Only `MANAGE ACCESS CONTROL` |
# MAGIC | Wins over | Grants on that object | Any grant, including ownership; metastore admins always exempt |
# MAGIC | Undo | `REVOKE` | `DROP POLICY` |
# MAGIC
# MAGIC ## Rules from the docs
# MAGIC - One distinct row filter per table and one distinct mask per column can resolve for a user; different functions mean an error.
# MAGIC - Fail closed: runtimes below 16.4, clones and OpenSharing are blocked for principals the policy applies to (principals in `EXCEPT` can run them).
# MAGIC - Lakeflow Spark Declarative Pipelines evaluate policies as the pipeline owner or run-as identity: add it to `EXCEPT`, or the materialized view or streaming table stores filtered or masked data.
# MAGIC - Do not delete a governed tag a policy uses: queries in the policy's scope fail until you update or drop the policy.
# MAGIC - Quotas: 100 policies per catalog, 100 per schema, 50 per table, 20 principals per policy (`TO` + `EXCEPT`).
# MAGIC
# MAGIC ## The checklist: ABAC policy or one-table rule?
# MAGIC 1. **Tag.** Same kind of data in more than one table? Create a governed tag and tag the **columns** directly.
# MAGIC 2. **Policy scope.** Attach at the highest level where the rule is always true: catalog, then schema.
# MAGIC 3. **Inheritance.** Use `WHEN` with catalog, schema or table tags to pick tables; column tags never inherit.
# MAGIC 4. **Who.** Restricted principals in `TO`; trusted exceptions (admins, the extract, transform, load (ETL) service principal, pipeline owners) in `EXCEPT`.
# MAGIC 5. **Ownership.** Owners must not remove the rule? ABAC.
# MAGIC 6. **Conflicts and compute.** Drop table-level rules that would resolve to a different function; check every reader uses serverless or Runtime 16.4+.
# MAGIC 7. **Verify.** `SHOW EFFECTIVE POLICIES` on a table, and query as each group.
# MAGIC
# MAGIC ## Reusable snippet: one email mask for every tagged column
# MAGIC ```sql
# MAGIC CREATE GOVERNED TAG pii VALUES ('email');
# MAGIC
# MAGIC ALTER TABLE workspace.gold.customers
# MAGIC   ALTER COLUMN email SET TAGS ('pii' = 'email');
# MAGIC
# MAGIC CREATE OR REPLACE POLICY gold_email_mask
# MAGIC ON SCHEMA workspace.gold
# MAGIC COLUMN MASK workspace.gold.email_mask
# MAGIC TO `account users`
# MAGIC FOR TABLES
# MAGIC MATCH COLUMNS has_tag_value('pii', 'email') AS em
# MAGIC ON COLUMN em;
# MAGIC
# MAGIC SHOW EFFECTIVE POLICIES ON TABLE workspace.gold.customers;
# MAGIC
# MAGIC -- Undo
# MAGIC DROP POLICY gold_email_mask ON SCHEMA workspace.gold;
# MAGIC ```
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC The `gold_email_mask` policy above is on the `workspace.gold` schema. A data engineer creates `workspace.gold.leads` with an `email` column and runs `ALTER TABLE workspace.gold.leads SET TAGS ('pii' = 'email')`. They do not tag any column. An analyst outside `email_readers` queries `leads`. What do they see in `email`?
# MAGIC - A) `REDACTED`, because the table tag is inherited by its columns
# MAGIC - B) The real email addresses, because `MATCH COLUMNS` checks tags set directly on columns
# MAGIC - C) An error, because a new table needs its own policy
# MAGIC - D) No rows, because the policy filters the table
# MAGIC
# MAGIC Answer: **B.** Tags inherit from catalogs and schemas down to tables, but never to columns. Fix: `ALTER TABLE workspace.gold.leads ALTER COLUMN email SET TAGS ('pii' = 'email')`; the existing policy then covers the table with no new policy.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Besides `EXECUTE` on the function, which privilege lets you create a row filter policy `ON SCHEMA workspace.gold`?
# MAGIC 2. A column mask policy on the `workspace` catalog matches columns tagged `pii = email`. Next month a new schema and a new table with a tagged `email` column are created. What happens?
# MAGIC 3. A table has a table-level column mask on `email` using `f1`, and an ABAC policy masks the same column for the same user with `f2`. What happens when that user queries it?
# MAGIC
# MAGIC Solution: 1) `MANAGE` on the schema, or ownership of it. 2) The table is masked automatically: a catalog policy covers every matching table in its scope. 3) An error: only one distinct column mask can resolve per column for a user.
# MAGIC
# MAGIC Previous lesson: A18 https://youtu.be/iDDqatAPevU. Next lesson (A20): Git folders and Declarative Automation Bundles (part 1).
# MAGIC
# MAGIC ## Cell 9: cleanup
# MAGIC Drops the two policies first, then the tables and functions, then only the governed tags cell 4 created (never delete a tag while a policy uses it), and the `gold` schema only if cell 1 created it.

# COMMAND ----------

for p in ["gold_region_filter", "gold_email_mask"]:
    try: spark.sql(f"DROP POLICY {p} ON SCHEMA workspace.gold")
    except Exception as e: print(p, str(e)[:80])
for t in ["orders", "customers"]:
    spark.sql(f"DROP TABLE IF EXISTS workspace.gold.{t}")
for f in ["email_mask", "orders_region_filter"]:
    spark.sql(f"DROP FUNCTION IF EXISTS workspace.gold.{f}")
for tag in globals().get("made_tags", []):
    spark.sql(f"DROP GOVERNED TAG {tag}")
if globals().get("made_gold", False):
    spark.sql("DROP SCHEMA workspace.gold")
