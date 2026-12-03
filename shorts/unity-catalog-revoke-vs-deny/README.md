# DENY vs REVOKE: Remove Access in Unity Catalog (GRANT, REVOKE and DENY)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A17, GRANT, REVOKE and DENY](../../lessons/associate-certification/a17-grant-revoke-deny/) in the Databricks Data Engineer Associate Series. Exam guide Section 7, Governance and Security.

`GRANT` gives a privilege on a securable (catalog, schema, table) to a principal (user, group or service principal). `REVOKE` removes a granted privilege ([GRANT](https://docs.databricks.com/aws/en/sql/language-manual/security-grant), [REVOKE](https://docs.databricks.com/aws/en/sql/language-manual/security-revoke)). `DENY` blocks a privilege and wins over grants, but the `DENY` statement is not supported by Unity Catalog: it applies only to the legacy `hive_metastore` catalog, and you undo it with `REVOKE` ([DENY](https://docs.databricks.com/aws/en/sql/language-manual/security-deny)).

A17 exam-style question: contractors must stop reading `workspace.gold.daily_sales`. Which statement do you run? Answer: `REVOKE SELECT ON TABLE workspace.gold.daily_sales FROM contractors`. In Unity Catalog a principal has a privilege only if it was granted, directly, through a group, or inherited.

```sql
GRANT USE CATALOG ON CATALOG workspace TO analysts;
GRANT USE SCHEMA, SELECT ON SCHEMA workspace.gold TO analysts;  -- current and future tables
SHOW GRANTS contractors ON SCHEMA workspace.gold;
REVOKE SELECT ON SCHEMA workspace.gold FROM contractors;        -- revoke where it was granted
```

Reading a table needs `USE CATALOG`, `USE SCHEMA` and `SELECT` ([privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/privileges-reference)). Privileges inherit down from catalog to schema to table, including future objects, so revoke at the level where the grant was made ([permissions concepts](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/permissions-concepts)).

Free Edition: legacy features are not supported, so `DENY` cannot be run, and a single-user workspace cannot fully test group grants. `SHOW GRANTS` and the Permissions tab in Catalog Explorer work on your own objects.

## Memory trick

GRANT gives. REVOKE takes back. Unity Catalog has no DENY.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
