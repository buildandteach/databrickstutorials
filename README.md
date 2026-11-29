# databrickstutorials

Build and Teach lessons for Databricks Free Edition.

The first track is **Associate fundamentals**. It starts with managed Delta tables and is the base later lessons can build toward Professional skills.

Each lesson folder includes a 1–2 page cheat sheet, linked in the table below. Future lessons need a matching PDF: add the sheet in [`cheatsheets/generate_cheatsheets.py`](cheatsheets/generate_cheatsheets.py), run that script from the repository root, commit `cheatsheet.pdf`, and link it from the lesson README and this index.

| Lesson | Cheat sheet | What you practice |
|---|---|---|
| [01 First Delta Lake table](lessons/associate-fundamentals/01-first-delta-lake-table/) | [PDF](lessons/associate-fundamentals/01-first-delta-lake-table/cheatsheet.pdf) | Managed Delta tables, SQL and PySpark reads, `UPDATE`, `DESCRIBE HISTORY`, and time travel |
| [02 Clean and transform with PySpark](lessons/associate-fundamentals/02-clean-transform-pyspark/) | [PDF](lessons/associate-fundamentals/02-clean-transform-pyspark/cheatsheet.pdf) | `select`, `filter`, null handling, `withColumn`, and a `mode("error")` Delta write |
| [03 Join and aggregate with PySpark](lessons/associate-fundamentals/03-join-aggregate-pyspark/) | [PDF](lessons/associate-fundamentals/03-join-aggregate-pyspark/cheatsheet.pdf) | Inner and left joins, join grain, and a `mode("error")` region summary |
| [04 Ingest files with Auto Loader](lessons/associate-fundamentals/04-autoloader-ingestion/) · [video](https://youtu.be/4HEnm4xL1_0) | [PDF](lessons/associate-fundamentals/04-autoloader-ingestion/cheatsheet.pdf) | Incremental CSV ingestion into one bronze Delta table |
| [05 Query and analyze with PySpark, part 1 of 3](lessons/associate-fundamentals/05-query-analyze-pyspark-part1/) · [video](https://youtu.be/Wh3oLjesxTc) | [PDF](lessons/associate-fundamentals/05-query-analyze-pyspark-part1/cheatsheet.pdf) | Select, filter, derived columns, and nulls. Read-only. [Short](shorts/select-filter-nulls/) |
| [06 Query and analyze with PySpark, part 2 of 3](lessons/associate-fundamentals/06-query-analyze-pyspark-part2/) · [video](https://youtu.be/H3Et0gWCnek) | [PDF](lessons/associate-fundamentals/06-query-analyze-pyspark-part2/cheatsheet.pdf) | `groupBy`, aggregations, and window functions. Read-only. [Short](shorts/groupby-aggregations/) |
| [07 Query and analyze with PySpark, part 3 of 3](lessons/associate-fundamentals/07-query-analyze-pyspark-part3/) · [video](https://youtu.be/sqNHVjQdz9M) | [PDF](lessons/associate-fundamentals/07-query-analyze-pyspark-part3/cheatsheet.pdf) | Spark SQL, then one `mode("error")` summary table. [Short](shorts/spark-sql-delta/) |
| [08 SQL Editor, part 1 of 3](lessons/associate-fundamentals/08-sql-editor-part1/) · [video](https://youtu.be/wDC8HrQTWms) | [PDF](lessons/associate-fundamentals/08-sql-editor-part1/cheatsheet.pdf) | `SELECT`, `WHERE`, `ORDER BY`, `CASE`, and nulls. Read-only |
| [09 SQL Editor, part 2 of 3](lessons/associate-fundamentals/09-sql-editor-part2/) · [video](https://youtu.be/Ak80Ui1nSFQ) | [PDF](lessons/associate-fundamentals/09-sql-editor-part2/cheatsheet.pdf) | `GROUP BY`, `HAVING`, joins, CTEs, and windows. Read-only |
| [10 SQL Editor, part 3 of 3](lessons/associate-fundamentals/10-sql-editor-part3/) · [video](https://youtu.be/D_a9o4xdJtM) | [PDF](lessons/associate-fundamentals/10-sql-editor-part3/cheatsheet.pdf) | Managed tables and a saved region/category summary |

Lessons 05–07 are one series, Query and Analyze Data with PySpark. Parts 1 and 2 only read the in-memory sample. Part 3 writes a new `bt_query_<suffix>` schema.

Lessons 08–10 are one series, Query and Analyze Data with the Databricks SQL Editor. Parts 1 and 2 only query an inline sample. Part 3 creates schema `bt_sql_6aab57cf80df`.

Open each lesson README for Free Edition setup. Lesson 01 uses fictional customers and orders in `byte_delta_demo_20261106`. Lesson 02 uses eight fictional orders and writes a new `bt_clean_orders_<suffix>` schema. Lesson 03 uses four customers and six orders and writes a new `bt_joins_<suffix>` schema. Lesson 04 writes a new `bt_ingest_<suffix>` schema. Lessons 03–07 ship the supplied cheat-sheet PDFs; those companion packages did not include generator source for the lesson PDFs.

## Associate certification series

Daily lessons mapped to the August 2026 Databricks Certified Data Engineer Associate exam guide sections. Independent educational content, not affiliated with or endorsed by Databricks, and not an exam guarantee.

| Lesson | Cheat sheet | What you practice | Video |
|---|---|---|---|
| [A01 Platform tour](lessons/associate-certification/a01-platform-tour/) | [PDF](lessons/associate-certification/a01-platform-tour/cheatsheet.pdf) | Control vs compute plane, Unity Catalog catalog.schema.table, a managed Delta table, DESCRIBE DETAIL/HISTORY, serverless notebook vs SQL warehouse, compute cost models | [youtu.be/PglvHIK-QmU](https://youtu.be/PglvHIK-QmU) |
| [A02 Ingestion patterns](lessons/associate-certification/a02-ingestion-patterns/) | [PDF](lessons/associate-certification/a02-ingestion-patterns/cheatsheet.pdf) | Batch, streaming and incremental loads, a managed volume, a batch overwrite, and Auto Loader append | [youtu.be/cLrBSH5DXIQ](https://youtu.be/cLrBSH5DXIQ) |
| [A03 COPY INTO incremental loading](lessons/associate-certification/a03-copy-into/) | [PDF](lessons/associate-certification/a03-copy-into/cheatsheet.pdf) | COPY INTO from a volume, idempotent file loads, schema evolution with mergeSchema, and when to choose Auto Loader | [youtu.be/LS0gDlRD_1g](https://youtu.be/LS0gDlRD_1g) |
| [A04 · Auto Loader Schema Evolution](lessons/associate-certification/a04-autoloader-schema-evolution/) · [autoloader_schema_a04.ipynb](lessons/associate-certification/a04-autoloader-schema-evolution/autoloader_schema_a04.ipynb) | [PDF](lessons/associate-certification/a04-autoloader-schema-evolution/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 4. Auto Loader schema inference and evolution, schemaLocation, schemaEvolutionMode, rescued data, and mergeSchema | [youtu.be/AzpWro9XjJY](https://youtu.be/AzpWro9XjJY) |
| [A05 · JSON and nested data with explode](lessons/associate-certification/a05-json-explode/) | [PDF](lessons/associate-certification/a05-json-explode/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 5. JSON Lines into a nested bronze table, dot notation, explode and explode_outer, and a flat silver item table | [youtu.be/r70MNc5Kla8](https://youtu.be/r70MNc5Kla8) |
| [A06 · Choosing an ingestion method: Lakeflow Connect, JDBC and REST](lessons/associate-certification/a06-ingestion-methods/) | [PDF](lessons/associate-certification/a06-ingestion-methods/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 6. Lakeflow Connect, JDBC and REST, when to choose Auto Loader, and a simulated paginated API into a governed table | [youtu.be/-O0mWjGb1gI](https://youtu.be/-O0mWjGb1gI) |
| [A07 · Bronze to silver cleaning with PySpark and SQL](lessons/associate-certification/a07-bronze-to-silver/) | [PDF](lessons/associate-certification/a07-bronze-to-silver/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 7. Bronze strings into a new silver table, try_cast instead of cast, dropna and fillna, split and rename, and a SQL CTAS | [youtu.be/daDUswtJYTM](https://youtu.be/daDUswtJYTM) |
| [A08 · Joins and unions (inner, left, broadcast, cross, union)](lessons/associate-certification/a08-joins-unions/) | [PDF](lessons/associate-certification/a08-joins-unions/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 8. Inner and left joins, broadcast of small dimensions, a cross join, and union versus UNION ALL | [youtu.be/aaQKkzPOJOw](https://youtu.be/aaQKkzPOJOw) |
| [A09 · Deduplication and aggregates (dropDuplicates, row_number, count, approx_count_distinct, summary)](lessons/associate-certification/a09-dedup-aggregates/) | [PDF](lessons/associate-certification/a09-dedup-aggregates/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 9. dropDuplicates keeps a row, row_number keeps the latest, then count, approx_count_distinct, and summary | [youtu.be/5ZNyoawWl2k](https://youtu.be/5ZNyoawWl2k) |
| [A10 · Gold layer: views, materialized views and streaming tables](lessons/associate-certification/a10-gold-layer-views/) | [PDF](lessons/associate-certification/a10-gold-layer-views/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 10. A view recomputes on read, a materialized view refreshes stored results, and a streaming table reads each row once | [youtu.be/SfraZYqXsy4](https://youtu.be/SfraZYqXsy4) |
| [A11 · Data quality checks: expectations, quarantine and constraints](lessons/associate-certification/a11-data-quality-checks/) | [PDF](lessons/associate-certification/a11-data-quality-checks/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 11. Expectations warn, drop, or fail, bad rows go to quarantine, and CHECK constraints reject the whole write | [youtu.be/elC06n1aVz0](https://youtu.be/elC06n1aVz0) |
| [A12 · Spark tuning basics: shuffle partitions, memory, broadcast threshold, re-measure](lessons/associate-certification/a12-spark-tuning-basics/) | [PDF](lessons/associate-certification/a12-spark-tuning-basics/cheatsheet.pdf) | Databricks Data Engineer Associate Exam Prep, Lesson 12. Shuffle partitions, executor memory, and the broadcast threshold, then change one setting and re-measure | Video coming soon |

## Shorts

Each published Short has its own one-page cheat sheet. A Short sheet is the video's definition and example, not a summary of a long lesson. Future Shorts need a sheet too: add it in [`cheatsheets/generate_short_cheatsheets.py`](cheatsheets/generate_short_cheatsheets.py), run that script from the repository root, commit `shorts/<topic>/cheatsheet.pdf`, and add a row to this table.

| Short | Video | Cheat sheet |
|---|---|---|
| What is a lakehouse? | [youtube.com/shorts/LB9BbsPiJX0](https://youtube.com/shorts/LB9BbsPiJX0) | [PDF](shorts/lakehouse/cheatsheet.pdf) |
| What is Databricks? | [youtube.com/shorts/P2MW-ws3pUQ](https://youtube.com/shorts/P2MW-ws3pUQ) | [PDF](shorts/databricks/cheatsheet.pdf) |
| What is Delta Lake? | [youtube.com/shorts/Wh7SJFTdJWs](https://youtube.com/shorts/Wh7SJFTdJWs) | [PDF](shorts/delta-lake/cheatsheet.pdf) |
| What is a Spark DataFrame? | [youtube.com/shorts/qQPjfrxBsRI](https://youtube.com/shorts/qQPjfrxBsRI) | [PDF](shorts/dataframe/cheatsheet.pdf) |
| What is a Databricks notebook? | [youtube.com/shorts/JlCLoWxcSg8](https://youtube.com/shorts/JlCLoWxcSg8) | [PDF](shorts/notebook/cheatsheet.pdf) |
| What are ACID transactions? | [youtube.com/shorts/gtamYg4ylX4](https://youtube.com/shorts/gtamYg4ylX4) | [PDF](shorts/acid-transactions/cheatsheet.pdf) |
| What is Apache Spark? | [youtube.com/shorts/Gv6Xpn_zwpY](https://youtube.com/shorts/Gv6Xpn_zwpY) | [PDF](shorts/apache-spark/cheatsheet.pdf) |
| Delta Lake vs. Parquet | [youtube.com/shorts/OHsaXYJfSVk](https://youtube.com/shorts/OHsaXYJfSVk) | [PDF](shorts/delta-vs-parquet/cheatsheet.pdf) |
| What is a data lake? | [youtube.com/shorts/yM5bQyyQkx4](https://youtube.com/shorts/yM5bQyyQkx4) | [PDF](shorts/data-lake/cheatsheet.pdf) |
| Select and filter rows in PySpark | [youtube.com/shorts/PEDSIxOwqo4](https://youtube.com/shorts/PEDSIxOwqo4) | [PDF](shorts/select-filter-nulls/cheatsheet.pdf) |
| groupBy aggregations in PySpark | [youtube.com/shorts/nzDoDiGYpdo](https://youtube.com/shorts/nzDoDiGYpdo) | [PDF](shorts/groupby-aggregations/cheatsheet.pdf) |
| Spark SQL and a safe Delta write | [youtube.com/shorts/db0g-hUIFJc](https://youtube.com/shorts/db0g-hUIFJc) | [PDF](shorts/spark-sql-delta/cheatsheet.pdf) |
| Choose Databricks Compute by Workload | [youtu.be/jB1ayvonDas](https://youtu.be/jB1ayvonDas) | [PDF](shorts/compute-choice/cheatsheet.pdf) |
| Auto Loader: Load Only New Files · [Lesson 2, Ingestion Patterns](lessons/associate-certification/a02-ingestion-patterns/) | [youtube.com/shorts/Bv2EzzZoSnI](https://youtube.com/shorts/Bv2EzzZoSnI) | [PDF](shorts/auto-loader-checkpoint/cheatsheet.pdf) |
| COPY INTO: Rerun Loads 0 Rows · [Lesson A03, COPY INTO Incremental Loading](lessons/associate-certification/a03-copy-into/) | [youtube.com/shorts/j2Hz6lvYsz0](https://youtube.com/shorts/j2Hz6lvYsz0) | [PDF](shorts/copy-into-idempotent/cheatsheet.pdf) |
| Auto Loader: A New Column Fails Once · [Lesson A04, Auto Loader Schema Evolution](lessons/associate-certification/a04-autoloader-schema-evolution/) | [youtube.com/shorts/OEVf6PPOcVY](https://youtube.com/shorts/OEVf6PPOcVY) | [PDF](shorts/auto-loader-new-column-fails/cheatsheet.pdf) |
| explode vs explode_outer: 3 Rows or 5 · [Lesson A05, JSON and Nested Data with explode](lessons/associate-certification/a05-json-explode/) | [youtube.com/shorts/uK2g4muf03c](https://youtube.com/shorts/uK2g4muf03c) | [PDF](shorts/explode-vs-explode-outer/cheatsheet.pdf) |
| Lakeflow Connect vs JDBC: SQL Server Deletes · [Lesson A06, Choosing an Ingestion Method](lessons/associate-certification/a06-ingestion-methods/) | [youtube.com/shorts/CkzOkBrxHFo](https://youtube.com/shorts/CkzOkBrxHFo) | [PDF](shorts/lakeflow-connect-cdc-vs-jdbc/cheatsheet.pdf) |
| PySpark cast vs try_cast: One N/A Fails the Job · [Lesson A07, Bronze to Silver Cleaning](lessons/associate-certification/a07-bronze-to-silver/) | [youtube.com/shorts/IdarA3rFTIE](https://youtube.com/shorts/IdarA3rFTIE) | [PDF](shorts/pyspark-cast-vs-try-cast/cheatsheet.pdf) |
| PySpark union vs UNION ALL: Duplicates Are Kept · [Lesson A08, Joins and Unions](lessons/associate-certification/a08-joins-unions/) | [youtube.com/shorts/H_MMKRj7CYk](https://youtube.com/shorts/H_MMKRj7CYk) | [PDF](shorts/pyspark-union-vs-union-all/cheatsheet.pdf) |
| PySpark dropDuplicates Trap: The Latest Row Is Not Guaranteed · [Lesson A09, Deduplication and Aggregates](lessons/associate-certification/a09-dedup-aggregates/) | [youtube.com/shorts/PdoTF8ZuEEY](https://youtube.com/shorts/PdoTF8ZuEEY) | [PDF](shorts/pyspark-dropduplicates-latest-row/cheatsheet.pdf) |
| Streaming Table vs Materialized View: Late Updates Need a Materialized View · [Lesson A10, Gold Layer: Views, Materialized Views and Streaming Tables](lessons/associate-certification/a10-gold-layer-views/) | [youtube.com/shorts/4IzxZmbNL_s](https://youtube.com/shorts/4IzxZmbNL_s) | [PDF](shorts/streaming-table-vs-materialized-view/cheatsheet.pdf) |
| Pipeline Expectations: Warn, Drop or Fail? A Warn-Only Check Still Writes Bad Rows · [Lesson A11, Data Quality Checks](lessons/associate-certification/a11-data-quality-checks/) | [youtube.com/shorts/CPzuIseNHF0](https://youtube.com/shorts/CPzuIseNHF0) | [PDF](shorts/expectations-warn-drop-fail/cheatsheet.pdf) |
| Broadcast Join Threshold: Restore It, Then Re-measure (Spark Tuning Basics) · [Lesson A12, Spark Tuning Basics](lessons/associate-certification/a12-spark-tuning-basics/) | Coming soon | [PDF](shorts/broadcast-threshold-remeasure/cheatsheet.pdf) |
| Lakeflow Jobs: Gold Ran Before Silver? Add the Dependency (Tasks and Dependencies) · [Lesson A13, Lakeflow Jobs: Tasks and Dependencies](lessons/associate-certification/a13-lakeflow-jobs-tasks-dependencies/) | Coming soon | [PDF](shorts/lakeflow-jobs-missing-dependency/cheatsheet.pdf) |
