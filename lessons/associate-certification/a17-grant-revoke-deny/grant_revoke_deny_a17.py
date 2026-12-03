# Databricks notebook source
# MAGIC %md
# MAGIC # GRANT, REVOKE and DENY in Unity Catalog
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A17 · Exam guide (Aug 2026) Section 7, Governance and Security (15%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered:
# MAGIC - Configure access controls using the UI and SQL by applying GRANT, REVOKE, and DENY privileges to principals (users, groups, and service principals) at appropriate levels of the security hierarchy.
# MAGIC
# MAGIC On the job: the `analysts` group reads `workspace.gold.daily_sales` for the dashboard and nothing in `silver`. Only the pipeline's service principal writes `workspace.silver` and `workspace.gold`. The `data_engineers` group had `MODIFY` on `gold` during development, which we take back.
# MAGIC
# MAGIC **Free Edition (single user):** you can run `GRANT`, `REVOKE` and `SHOW GRANTS` on objects you own (cells 1 to 6) and use the Permissions tab in Catalog Explorer. Steps that need a **second principal** (the `analysts` and `data_engineers` groups, a service principal, signing in as a second reader) are shown as code from the docs in `paid_workspace_only.sql` and below, not as runnable cells. `DENY` cannot run at all: it needs legacy Hive metastore table access control, and Free Edition lists legacy features as not supported (checked Dec 3, 2026).
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran Lesson A16, run its cleanup cell first). Cells 4 and 6 grant to the built-in `account users` group and revoke it again; in Free Edition that group is just you. Run the cleanup cell at the end.
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (GRANT, REVOKE, DENY, SHOW GRANTS, Manage privileges in Unity Catalog, Unity Catalog privileges reference; checked Dec 3, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## GRANT, REVOKE and DENY
# MAGIC | Statement | What it does | Where it works |
# MAGIC |---|---|---|
# MAGIC | `GRANT priv ON securable TO principal` | Gives a privilege | Unity Catalog and the legacy Hive metastore |
# MAGIC | `REVOKE priv ON securable FROM principal` | Removes a privilege that was granted (or, in the Hive metastore, denied) | Unity Catalog and the legacy Hive metastore |
# MAGIC | `DENY priv ON securable TO principal` | Blocks a privilege, and wins over any grant | **Only** the `hive_metastore` catalog, under legacy table access control |
# MAGIC
# MAGIC The DENY reference page: "This function is not supported by Unity Catalog." To undo a legacy `DENY`, `REVOKE` the same privilege. ABAC (attribute-based access control) DENY policies (Beta) are a separate Unity Catalog feature built on governed tags; they are not the `DENY` statement.
# MAGIC
# MAGIC **Read one table:** `USE CATALOG` on the catalog + `USE SCHEMA` on the schema + `SELECT` on the table (or inherited from the schema or catalog). `SELECT` alone is not enough. **Write:** `MODIFY` (insert, update, delete) also needs `SELECT` and the two usage privileges.
# MAGIC
# MAGIC **Inheritance:** a grant on a catalog covers all current and future schemas and their objects; a grant on a schema covers all current and future tables, views, volumes and functions in it. Metastore grants do not inherit (`READ METADATA` is the exception). `REVOKE` removes a grant made on that object, so revoke at the level where the grant was made.
# MAGIC
# MAGIC Memory trick: **GRANT gives. REVOKE takes back. Unity Catalog has no DENY.**

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: a new practice schema
# MAGIC Stops if `workspace.gold` already exists.

# COMMAND ----------

names = [r[0] for r in spark.sql(
    "SHOW SCHEMAS IN workspace").collect()]
assert "gold" not in names, "gold exists"

spark.sql("USE CATALOG workspace")
spark.sql("CREATE SCHEMA gold")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: the table the analysts read
# MAGIC Three fictional rows. You create the table, so you own it, and an owner can grant privileges on it.

# COMMAND ----------

spark.sql("""CREATE TABLE workspace.gold.daily_sales (
  order_date   DATE,
  state        STRING,
  total_amount DECIMAL(12,2))""")
spark.sql("""INSERT INTO workspace.gold.daily_sales
  VALUES ('2026-11-29', 'TX',  64.50),
         ('2026-11-29', 'OK',  43.00),
         ('2026-11-30', 'TX', 120.00)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: what is in place? SHOW GRANTS
# MAGIC `SHOW GRANTS` lists every privilege that affects the object: granted, inherited (and, in the legacy Hive metastore, denied). Columns (docs): `principal`, `actionType`, `objectType`, `objectKey`. `objectType` tells you where a grant was made (table, schema or catalog). Owners are not listed with `ALL PRIVILEGES`; ownership implies it. Expected: grants inherited from the `workspace` catalog may appear with `objectType` CATALOG.

# COMMAND ----------

spark.sql("""SHOW GRANTS
  ON TABLE workspace.gold.daily_sales""") \
  .show(truncate=False)

# columns: principal, actionType,
#          objectType, objectKey
# objectType tells you WHERE a grant was made
# owners are not listed with ALL PRIVILEGES

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: GRANT, check, REVOKE
# MAGIC Grants `SELECT` to the built-in `account users` group, shows it, then removes it with `REVOKE ... FROM`. Names with spaces or special characters go in backticks. Expected (docs): a `SELECT  TABLE` row after the grant, gone after the revoke.
# MAGIC
# MAGIC **Free Edition:** you are the only user, so this proves the syntax and the grant list, not what a second reader sees. If your workspace does not accept `account users`, set `who` to your own email in backticks.

# COMMAND ----------

who = "`account users`"   # or your own email
t = "workspace.gold.daily_sales"

spark.sql(f"GRANT SELECT ON TABLE {t} TO {who}")
spark.sql(f"SHOW GRANTS {who} ON TABLE {t}").show()
# expected: account users  SELECT  TABLE

spark.sql(f"REVOKE SELECT ON TABLE {t} FROM {who}")
spark.sql(f"SHOW GRANTS {who} ON TABLE {t}").show()
# expected: the TABLE row is gone

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: try DENY on a Unity Catalog table
# MAGIC Expected (docs): it fails, because `DENY` is not supported by Unity Catalog. The exact error text can vary. In Unity Catalog, remove access with `REVOKE`.

# COMMAND ----------

try:
    spark.sql(f"DENY SELECT ON TABLE {t} TO {who}")
    print("DENY ran (not expected in Unity Catalog)")
except Exception as e:
    print("DENY failed, as expected:")
    print(str(e)[:120])

# Unity Catalog: remove access with REVOKE

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: inheritance and the REVOKE trap
# MAGIC A schema grant covers tables created later (`weekly_sales`). `SHOW GRANTS` on the new table shows `SELECT` with `objectType` SCHEMA. Revoking on the table does nothing to the schema grant (a `REVOKE` succeeds even when that privilege was never granted), so the row stays until you revoke on the schema. Expected outputs are from the docs.

# COMMAND ----------

spark.sql(f"GRANT SELECT ON SCHEMA workspace.gold TO {who}")
spark.sql("""CREATE TABLE workspace.gold.weekly_sales
  AS SELECT * FROM workspace.gold.daily_sales""")

spark.sql(f"""SHOW GRANTS {who}
  ON TABLE workspace.gold.weekly_sales""").show()
# expected: SELECT  SCHEMA  workspace.gold
#   the new table inherits the schema grant

spark.sql(f"""REVOKE SELECT
  ON TABLE workspace.gold.weekly_sales FROM {who}""")
spark.sql(f"""SHOW GRANTS {who}
  ON TABLE workspace.gold.weekly_sales""").show()
# expected: the SCHEMA row is still there

spark.sql(f"REVOKE SELECT ON SCHEMA workspace.gold FROM {who}")
# now it is gone: revoke where you granted

# COMMAND ----------

# MAGIC %md
# MAGIC ## Second-principal steps (code only in Free Edition)
# MAGIC These need the `analysts` and `data_engineers` groups and a service principal. They are in `paid_workspace_only.sql` too.
# MAGIC ```sql
# MAGIC -- Analysts: read gold, nothing else
# MAGIC GRANT USE CATALOG ON CATALOG workspace TO analysts;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO analysts;
# MAGIC GRANT SELECT      ON TABLE   workspace.gold.daily_sales TO analysts;
# MAGIC GRANT SELECT ON SCHEMA workspace.gold TO analysts;   -- every gold table, now and later
# MAGIC
# MAGIC -- Pipeline service principal (placeholder application ID)
# MAGIC GRANT USE CATALOG ON CATALOG workspace TO `00000000-0000-0000-0000-000000000000`;
# MAGIC GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA workspace.silver TO `00000000-0000-0000-0000-000000000000`;
# MAGIC GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA workspace.gold   TO `00000000-0000-0000-0000-000000000000`;
# MAGIC
# MAGIC -- Take back write access from people
# MAGIC SHOW GRANTS data_engineers ON SCHEMA workspace.gold;
# MAGIC REVOKE MODIFY ON SCHEMA workspace.gold FROM data_engineers;
# MAGIC ```
# MAGIC Grant to groups, not to each person. The creator of an object becomes its owner; transfer with `ALTER TABLE ... OWNER TO`.
# MAGIC
# MAGIC ## The same steps in the UI (Catalog Explorer)
# MAGIC 1. Click **Catalog** and select the catalog, schema or table.
# MAGIC 2. Open the **Permissions** tab.
# MAGIC 3. Click **Grant**, enter a user's email or a group name, pick the privileges, and click **OK**.
# MAGIC 4. To revoke, select a granted privilege on the same tab, click **Revoke**, and confirm.
# MAGIC
# MAGIC Who can grant or revoke: the object's owner, the owner of the parent catalog or schema, a user with `MANAGE` on the object, or a metastore admin.
# MAGIC
# MAGIC ## The checklist: before you grant or revoke
# MAGIC 1. **Principal.** User, group or service principal? Prefer groups for people, and a service principal for pipelines and jobs.
# MAGIC 2. **Securable level.** One table, or everything in the schema now and later? Grant at the lowest level that covers what they need.
# MAGIC 3. **Privilege.** Read is `SELECT`. Write is `MODIFY` (plus `SELECT`). Create is `CREATE TABLE` on the schema.
# MAGIC 4. **Usage privileges.** Did you also grant `USE CATALOG` and `USE SCHEMA`? Without them, `SELECT` does nothing.
# MAGIC 5. **Removing access.** In Unity Catalog, `REVOKE` at the level where the grant was made. `DENY` only exists in the legacy Hive metastore.
# MAGIC 6. **Verify.** Run `SHOW GRANTS` on the table, the schema and the catalog.
# MAGIC
# MAGIC ## Reusable snippet: read-only access for a group
# MAGIC ```sql
# MAGIC GRANT USE CATALOG ON CATALOG workspace      TO analysts;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO analysts;
# MAGIC GRANT SELECT      ON SCHEMA  workspace.gold TO analysts;  -- current and future tables
# MAGIC SHOW GRANTS analysts ON SCHEMA workspace.gold;            -- verify
# MAGIC REVOKE SELECT ON SCHEMA workspace.gold FROM analysts;     -- undo (Unity Catalog has no DENY statement)
# MAGIC ```
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC The `analysts` group must read every current and future table in `workspace.gold`, and nothing in `workspace.silver`. They should not be able to change data. Which set of statements meets the requirement with the fewest grants?
# MAGIC - A) `GRANT SELECT ON TABLE workspace.gold.daily_sales TO analysts`, repeated for each gold table
# MAGIC - B) `GRANT USE CATALOG ON CATALOG workspace TO analysts` and `GRANT USE SCHEMA, SELECT ON SCHEMA workspace.gold TO analysts`
# MAGIC - C) `GRANT SELECT ON CATALOG workspace TO analysts`
# MAGIC - D) `GRANT ALL PRIVILEGES ON SCHEMA workspace.gold TO analysts`
# MAGIC
# MAGIC Answer: **B.** `USE CATALOG` and `USE SCHEMA` let the group in, and `SELECT` on the schema inherits to every current and future table in `gold`. A misses future tables and leaves out the usage privileges. C has no usage privileges, and a catalog-level `SELECT` would also cover `silver`. D includes `MODIFY`, so the analysts could change data.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. An analyst has `SELECT` on `workspace.gold.daily_sales`, but the query fails with a permission error. What is most likely missing?
# MAGIC 2. You granted `USE SCHEMA` and `SELECT` on the `gold` schema. Next week the pipeline creates `workspace.gold.weekly_sales`. Can the analysts read it (they already have `USE CATALOG`)?
# MAGIC 3. On a workspace that still uses legacy Hive metastore table access control, a user was denied `SELECT` on a `hive_metastore` table with `DENY`. How do you undo it?
# MAGIC
# MAGIC Solution: 1) `USE CATALOG` on `workspace` and `USE SCHEMA` on `workspace.gold`; reading needs all three privileges. 2) Yes: a privilege on a schema applies to all current and future tables in it. 3) `REVOKE SELECT ON TABLE ... FROM` the user. `REVOKE` removes a granted or denied privilege; a `GRANT` would not work, because in the Hive metastore a `DENY` takes precedence over grants.
# MAGIC
# MAGIC Previous lesson: A16 https://youtu.be/17F4INxFdtM. Next lesson (A18): row filters and column masks.
# MAGIC
# MAGIC ## Cleanup
# MAGIC Removes the practice grants (safe to rerun) and drops only the schema cell 1 created, with its two tables. Uncomment the last line to drop it.

# COMMAND ----------

for obj in ["TABLE workspace.gold.daily_sales", "SCHEMA workspace.gold"]:
    spark.sql(f"REVOKE SELECT ON {obj} FROM `account users`")
# spark.sql("DROP SCHEMA workspace.gold CASCADE")
