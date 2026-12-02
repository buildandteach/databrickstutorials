# DROP TABLE: Managed vs External, Are the Files Gone? (Unity Catalog)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A16, Managed vs. External Tables](../../lessons/associate-certification/a16-managed-vs-external-tables/) in the Databricks Data Engineer Associate Series. Exam guide Section 7, Governance and Security.

A managed table stores its data files in the managed storage of its schema or catalog, and Unity Catalog manages reads, writes, storage, layout and optimization. It is the default and recommended table type. An external table points at a `LOCATION` inside an external location registered in Unity Catalog. Unity Catalog manages its metadata, but not its files ([managed tables](https://docs.databricks.com/aws/en/tables/managed), [external tables](https://docs.databricks.com/aws/en/tables/external)).

A16 exam-style question: you drop `gold.daily_sales` (managed) and `vendor_raw.orders_drop` (external). What happens to the data files? Answer: the managed files are deleted after the recovery period (7 days by default), and the external files stay in storage. DROP on an external table removes only the metadata ([DROP TABLE](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-drop-table)).

```sql
DESCRIBE EXTENDED workspace.gold.daily_sales;    -- Type: MANAGED
DROP TABLE workspace.gold.daily_sales;           -- files deleted after the recovery period
SHOW TABLES DROPPED IN workspace.gold;
UNDROP TABLE workspace.gold.daily_sales;         -- within the recovery period
DROP TABLE workspace.vendor_raw.orders_drop;     -- external: metadata only, files stay
```

`UNDROP TABLE` recovers dropped managed and external tables within the recovery period ([UNDROP](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-undrop-table)). No `LOCATION` clause means managed; a `LOCATION` means external. `ALTER TABLE ... SET MANAGED` converts an external Delta table to managed and keeps the name, grants and history; `UNSET MANAGED` rolls it back within 14 days ([convert to managed](https://docs.databricks.com/aws/en/tables/convert-to-managed)).

Free Edition: custom storage locations are not supported, so external tables and `SET MANAGED` need a paid workspace. The managed side (create, `DESCRIBE EXTENDED`, `DROP`, `UNDROP`) is what you can practice in Free Edition.

## Memory trick

Whoever manages the files decides what DROP deletes. Managed means Unity Catalog manages them. External means you do.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
