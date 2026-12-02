# Databricks notebook source
# MAGIC %md
# MAGIC # Managed vs. External Tables: What Does DROP Delete?
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A16 · Exam guide (Aug 2026) Section 7, Governance and Security (15%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered:
# MAGIC - Differentiate between managed and external tables in Unity Catalog and perform basic operations (create, modify, delete, and convert between managed and external tables) on them.
# MAGIC
# MAGIC On the job: `workspace.gold.daily_sales` is the curated table behind the sales dashboard (managed: only Databricks writes it). The vendor's raw orders CSV files sit in cloud storage that the vendor writes to directly (external: `workspace.vendor_raw.orders_drop`, so a DROP can never delete the vendor's files).
# MAGIC
# MAGIC **Free Edition:** the managed half of this lesson works (cells 1 to 9). External tables need an external location on cloud storage that you connect yourself, and the Free Edition limitations page lists "Custom workspace storage locations" as not supported (checked Dec 2, 2026). So external tables, `SET MANAGED` and `UNSET MANAGED` need a **paid workspace**. They are shown here as text and in `paid_workspace_only.sql`, not as runnable cells.
# MAGIC
# MAGIC Safety: cell 1 stops if a schema named `gold` already exists in the `workspace` catalog, so nothing of yours is touched (if you ran Lessons A13 to A15, run their cleanup cells first). It creates only that NEW schema. Run the cleanup cell at the end when you are done.
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (managed tables, external tables, DROP TABLE, UNDROP, convert to managed; checked Dec 2, 2026). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Managed vs. external
# MAGIC | | Managed table | External table |
# MAGIC |---|---|---|
# MAGIC | Where the data files live | The managed storage location of the table's schema or catalog | A `LOCATION` you give, inside an external location registered in Unity Catalog |
# MAGIC | Who manages the files | Unity Catalog: reads, writes, storage, layout and optimization | You. Unity Catalog manages the metadata only |
# MAGIC | How you create it | `CREATE TABLE` with no `LOCATION` | `CREATE TABLE ... LOCATION '...'` |
# MAGIC | What `DROP TABLE` does | Removes the table. The data files are deleted after the recovery period (7 days by default) | Removes the metadata. The data files stay in your storage |
# MAGIC | Formats | Delta Lake (default) and Apache Iceberg | Delta, CSV, JSON, Avro, Parquet, ORC, text |
# MAGIC
# MAGIC Memory trick: **whoever manages the files decides what DROP deletes.**
# MAGIC
# MAGIC Privileges: both need `USE CATALOG`, `USE SCHEMA` and `CREATE TABLE` on the parent schema; an external table also needs `CREATE EXTERNAL TABLE` on the external location, and cannot overlap the location of managed tables. In PySpark, `df.write.saveAsTable(...)` makes a managed table; adding `.option("path", "s3://...")` makes an external one (paid workspace).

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
# MAGIC ## Cell 2: create a managed table (no LOCATION) and add three rows
# MAGIC No `LOCATION` clause means a managed table, Delta Lake by default. Nov 29 adds up to 107.50, Nov 30 to 120.00.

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
# MAGIC ## Cell 3: check one table with DESCRIBE EXTENDED
# MAGIC Expected (docs): the `Type` row says `MANAGED`, `Provider` says `delta`. The `Location` row shows the managed storage location.

# COMMAND ----------

d = spark.sql(
    "DESCRIBE EXTENDED workspace.gold.daily_sales")
d.filter("col_name IN ('Type', 'Provider')") \
 .show(truncate=False)

# expected: Type      MANAGED
#           Provider  delta

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: check many tables with the information schema
# MAGIC Expected (docs): `gold  daily_sales  MANAGED`. In a paid workspace `vendor_raw  orders_drop  EXTERNAL` would be a second row. If your workspace cannot read `system.information_schema`, use `workspace.information_schema.tables`.

# COMMAND ----------

spark.sql("""SELECT table_schema, table_name, table_type
  FROM system.information_schema.tables
  WHERE table_catalog = 'workspace'
    AND table_schema IN ('gold', 'vendor_raw')
""").show()

# expected: gold  daily_sales  MANAGED
# paid:     vendor_raw  orders_drop  EXTERNAL

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 5: modify with ALTER TABLE
# MAGIC The same commands work for an external table, because you use the table name. External-table catch: if a non-Databricks client, or path-based access inside Databricks, changes an external table's metadata, Unity Catalog does not sync it. Databricks recommends against that; if it happens, run `MSCK REPAIR TABLE ... SYNC METADATA`. Managed tables do not support path-based access.

# COMMAND ----------

spark.sql("""ALTER TABLE workspace.gold.daily_sales
  ADD COLUMNS (order_count INT)""")
spark.sql("""ALTER TABLE workspace.gold.daily_sales
  SET TBLPROPERTIES ('quality' = 'gold')""")
spark.sql("""COMMENT ON TABLE workspace.gold.daily_sales
  IS 'Curated daily sales for the dashboard'""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 6: delete with DROP TABLE
# MAGIC Managed: the table is removed and recoverable for 7 days by default; after the recovery period an asynchronous purge deletes the data files. External: only the metadata is removed and the files stay (you delete them in storage yourself). You must be the owner or have `MANAGE`. Expected (docs): `SHOW TABLES DROPPED` lists `daily_sales` with its table ID.

# COMMAND ----------

spark.sql("DROP TABLE workspace.gold.daily_sales")
spark.sql("""SHOW TABLES DROPPED
  IN workspace.gold""").show(truncate=False)

# expected: one row, daily_sales, with its table ID

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 7: recover with UNDROP
# MAGIC `UNDROP` recovers dropped managed **and** external tables in Unity Catalog inside the recovery period. Expected (docs): `3` rows back.
# MAGIC - Privileges, column spec and properties come back. Primary and foreign key constraints do not (re-add with `ALTER TABLE ... ADD CONSTRAINT`).
# MAGIC - If a table with the same name exists, rename it first with `ALTER TABLE ... RENAME TO`. To pick one of several: `UNDROP TABLE WITH ID '<id from SHOW TABLES DROPPED>'`.
# MAGIC - To undrop an external table you also need `CREATE EXTERNAL TABLE` on the external location, which must still exist.
# MAGIC - The recovery period can be 0 (no recovery) or 7 to 30 days per catalog or schema with `ALTER SCHEMA ... RETAIN DROPPED TO 30 DAYS` (Public Preview).
# MAGIC - For a gold table a dashboard depends on, `CREATE OR REPLACE TABLE` keeps history and privileges, unlike drop and re-create.

# COMMAND ----------

spark.sql("UNDROP TABLE workspace.gold.daily_sales")
print(spark.table(
    "workspace.gold.daily_sales").count())

# expected: 3

# COMMAND ----------

# MAGIC %md
# MAGIC ## Convert (paid workspace only)
# MAGIC ```sql
# MAGIC ALTER TABLE workspace.silver.customers_ext SET MANAGED;
# MAGIC ```
# MAGIC - Delta Lake table only. Databricks Runtime 17.3 LTS or above, or serverless. `OWNER` or `MANAGE` on the table.
# MAGIC - Keeps the table name, settings, permissions, views and history. Copies the data and Delta log to the managed location with no downtime, then a brief pause for writers. Restart streaming jobs afterward.
# MAGIC - For an external table do not add `MOVE` or `COPY` (foreign tables only; it fails with `DELTA_ALTER_TABLE_SET_MANAGED_UNSUPPORTED_COPY_MOVE_SYNTAX`).
# MAGIC - `CREATE TABLE AS SELECT` (CTAS) into a new managed table works, but Databricks recommends `SET MANAGED`: it keeps name, permissions and history, minimizes downtime and can be rolled back.
# MAGIC - Roll back within **14 days**: `ALTER TABLE workspace.silver.customers_ext UNSET MANAGED;`. After a rollback, time travel works by version, not by timestamp. There is no `SET EXTERNAL` command.
# MAGIC - The vendor's CSV drop zone is not Delta, so it cannot use `SET MANAGED`: load it into a managed bronze table with `COPY INTO` or Auto Loader (Lessons A03 and A04) and leave the vendor's files where they are.
# MAGIC
# MAGIC ## The checklist: managed or external?
# MAGIC 1. **Who owns the storage?** Only Databricks writes the data: managed. A vendor, another team or another tool owns the files: external.
# MAGIC 2. **What should DROP do?** Files must survive a DROP: external.
# MAGIC 3. **Who reads the files directly?** Non-Databricks clients that read by path: external. Unity Catalog privileges are not enforced on direct file access.
# MAGIC 4. **What format is it?** Delta or Iceberg can be managed. Existing CSV, JSON or Avro files stay external, or get loaded into a managed table.
# MAGIC 5. **When do you convert?** An external Delta table is now owned by Databricks: `SET MANAGED`, with 14 days to `UNSET MANAGED`.
# MAGIC 6. **Before any DROP**, check the type and the recovery period.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 8: the pre-drop check (builds the query)
# MAGIC What will DROP delete in this schema? Plain SQL, changes nothing.

# COMMAND ----------

pre_drop = """
  SELECT table_name, table_type,
    CASE table_type
      WHEN 'MANAGED'
        THEN 'DROP deletes files after recovery'
      WHEN 'EXTERNAL'
        THEN 'DROP removes metadata only'
      ELSE 'check the object type first'
    END AS what_drop_does
"""

pre_drop += """
  FROM system.information_schema.tables
  WHERE table_catalog = 'workspace'
    AND table_schema = 'gold'
  ORDER BY table_type, table_name"""

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 9: run the check, then read the schema
# MAGIC Expected (docs): `daily_sales  MANAGED  DROP deletes files after recovery`, and a `Recovery Period Hours` row in the schema description.

# COMMAND ----------

spark.sql(pre_drop).show(truncate=False)
# expected: daily_sales  MANAGED
#           DROP deletes files after recovery

spark.sql("DESCRIBE SCHEMA EXTENDED workspace.gold") \
     .show(truncate=False)
# expected: includes a Recovery Period Hours row

# COMMAND ----------

# MAGIC %md
# MAGIC ## Practice exam-style question (original)
# MAGIC `workspace.silver.customers_ext` is an external Delta table that the team registered two years ago. Today only Databricks jobs write to it, and the team wants predictive optimization and automatic cleanup of dropped data. They must keep the table name, the grants on it, and its history, with as little downtime as possible. What should the data engineer do?
# MAGIC - A) `CREATE TABLE workspace.silver.customers AS SELECT * FROM workspace.silver.customers_ext`, then drop the external table
# MAGIC - B) `ALTER TABLE workspace.silver.customers_ext SET MANAGED`
# MAGIC - C) `ALTER TABLE workspace.silver.customers_ext SET MANAGED COPY`
# MAGIC - D) Drop the external table and run `UNDROP TABLE` to bring it back as managed
# MAGIC
# MAGIC Answer: **B.** `SET MANAGED` converts an external Delta table to managed and keeps the name, settings, permissions, views and history with minimal downtime; roll back with `UNSET MANAGED` within 14 days. A creates a new table under a new name, so grants and history do not come along. C fails: `MOVE` and `COPY` are for foreign tables only. D restores the same external table; `UNDROP` does not change the table type.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Which `CREATE TABLE` clause makes a table external? What do you get without it?
# MAGIC 2. You run `DROP TABLE` on the external `workspace.vendor_raw.orders_drop`. What happens to the CSV files in the bucket?
# MAGIC 3. You ran `SET MANAGED` on `customers_ext` and want to go back. What command do you use, and for how long is it available?
# MAGIC
# MAGIC Solution: 1) The `LOCATION` clause. With no `LOCATION` you get a managed table in the default managed location. 2) Only the metadata is removed; the files stay in storage and you delete them yourself. 3) `ALTER TABLE ... UNSET MANAGED`, within 14 days (Databricks keeps the old data in the external location that long).
# MAGIC
# MAGIC Previous lesson: A15 https://youtu.be/S-lHh9yQoxY. Next lesson (A17): GRANT, REVOKE and DENY.
# MAGIC
# MAGIC ## Optional cleanup
# MAGIC Drops only the schema cell 1 created, with the table inside it.

# COMMAND ----------

# spark.sql("DROP SCHEMA workspace.gold CASCADE")
