# A16 Managed vs. external tables

Lesson A16 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition** (managed half) and a paid workspace (external half).

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 7, Governance and Security (15%)**:

- Differentiate between managed and external tables in Unity Catalog and perform basic operations (create, modify, delete, and convert between managed and external tables) on them.

Video: [youtu.be/17F4INxFdtM](https://youtu.be/17F4INxFdtM)

Previous lesson: [A15 Job triggers](../a15-job-triggers/). Companion Short: [drop-table-managed-vs-external](../../../shorts/drop-table-managed-vs-external/).

## On the job

`workspace.gold.daily_sales` is the curated table behind the sales dashboard. Only Databricks writes it, so it is **managed**. The vendor's raw orders CSV files sit in cloud storage that the vendor writes to directly (`workspace.vendor_raw.orders_drop`, example path `s3://example-vendor-drop/orders/`), so that table is **external** and a `DROP` can never delete the vendor's source files.

The trap: **the same `DROP TABLE` does two things.** Managed: the data files are deleted after the recovery period (7 days by default). External: only the metadata is removed and the files stay.

Memory trick: **Whoever manages the files decides what DROP deletes.**

## Free Edition vs paid workspace

| Works in Free Edition | Needs a paid workspace |
|---|---|
| Managed table: `CREATE TABLE` (no `LOCATION`), `DESCRIBE EXTENDED`, `ALTER TABLE`, `DROP TABLE`, `SHOW TABLES DROPPED`, `UNDROP TABLE`, information schema | External tables (`LOCATION` in an external location), `SET MANAGED`, `UNSET MANAGED` |

Free Edition does not support custom workspace storage locations (limitations page, checked Dec 2, 2026). The paid-only SQL is in `paid_workspace_only.sql`; it is not part of the notebook's runnable cells.

## Sample data only

Three fictional rows in one managed table (`workspace.gold.daily_sales`, Nov 29 and Nov 30, 2026). No download and no personal data. Cell 1 stops if a schema named `gold` already exists, so nothing of yours is touched.

## Managed vs. external

| | Managed table | External table |
|---|---|---|
| Where the data files live | The managed storage location of the table's schema or catalog | A `LOCATION` you give, inside an external location registered in Unity Catalog |
| Who manages the files | Unity Catalog | You (Unity Catalog manages the metadata only) |
| How you create it | `CREATE TABLE` with no `LOCATION` | `CREATE TABLE ... LOCATION '...'` |
| What `DROP TABLE` does | Table removed; files deleted after the recovery period (7 days by default) | Metadata removed; files stay in your storage |
| Formats | Delta Lake (default), Apache Iceberg | Delta, CSV, JSON, Avro, Parquet, ORC, text |

## Operations

```sql
-- check the type
DESCRIBE EXTENDED workspace.gold.daily_sales;
SELECT table_name, table_type FROM system.information_schema.tables;
-- delete and recover
DROP TABLE workspace.gold.daily_sales;
SHOW TABLES DROPPED IN workspace.gold;
UNDROP TABLE workspace.gold.daily_sales;
-- convert (paid workspace): Delta only, within 14 days you can UNSET MANAGED
ALTER TABLE workspace.silver.customers_ext SET MANAGED;
ALTER TABLE workspace.silver.customers_ext UNSET MANAGED;
```

## Checklist: managed or external?

1. **Who owns the storage?** Only Databricks writes it: managed. A vendor or another tool owns the files: external.
2. **What should DROP do?** Files must survive a DROP: external.
3. **Who reads the files by path?** Outside tools: external.
4. **What format?** Delta or Iceberg can be managed.
5. **Convert?** Databricks owns the table now: `SET MANAGED` (14 days to `UNSET MANAGED`).
6. **Before any DROP**, check the type and the recovery period.

## Practice

1. Which `CREATE TABLE` clause makes a table external? What do you get without it? **`LOCATION`. Without it, a managed table in the default managed location.**
2. You run `DROP TABLE` on the external `workspace.vendor_raw.orders_drop`. What happens to the CSV files in the bucket? **Only the metadata is removed. The files stay in storage.**
3. You ran `SET MANAGED` on `customers_ext` and want to go back. What command, and for how long? **`ALTER TABLE ... UNSET MANAGED`, within 14 days.**

Exam-style question: an external Delta table `customers_ext` must become managed and keep its name, grants and history with minimal downtime. **`ALTER TABLE workspace.silver.customers_ext SET MANAGED`** (not `SET MANAGED COPY`, not CTAS into a new name, not `UNDROP`).

## Files

| File | What it is |
|---|---|
| `managed_vs_external_a16.ipynb` | The lesson notebook (authoritative) |
| `managed_vs_external_a16.py` | Databricks source form of the same notebook |
| `paid_workspace_only.sql` | External table, DROP, SET MANAGED and UNSET MANAGED (paid workspace; not runnable in Free Edition) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** every output in the notebook is expected from the Databricks docs (managed tables, external tables, DROP TABLE, UNDROP, convert to managed; checked Dec 2, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
