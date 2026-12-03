# A17 GRANT, REVOKE and DENY

Lesson A17 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition** (single user) and a workspace with more principals (second-principal steps).

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 7, Governance and Security (15%)**:

- Configure access controls using the UI and SQL by applying GRANT, REVOKE, and DENY privileges to principals (users, groups, and service principals) at appropriate levels of the security hierarchy.

Video coming soon.

Previous lesson: [A16 Managed vs. external tables](../a16-managed-vs-external-tables/). Companion Short: [unity-catalog-revoke-vs-deny](../../../shorts/unity-catalog-revoke-vs-deny/).

## On the job

The `analysts` group reads `workspace.gold.daily_sales` for the dashboard and nothing in `workspace.silver`. Only the pipeline's service principal writes `silver` and `gold`. The `data_engineers` group had `MODIFY` on `gold` during development, and that grant is taken back.

The traps: **granting `SELECT` on one table when the analysts need the whole schema**, and **confusing `DENY` with `REVOKE`**. The `DENY` statement is not supported by Unity Catalog; it applies only to the legacy `hive_metastore` catalog. In Unity Catalog you remove access with `REVOKE`, at the level where the grant was made.

Memory trick: **GRANT gives. REVOKE takes back. Unity Catalog has no DENY.**

## GRANT, REVOKE and DENY

| Statement | What it does | Where it works |
|---|---|---|
| `GRANT priv ON securable TO principal` | Gives a privilege | Unity Catalog and the legacy Hive metastore |
| `REVOKE priv ON securable FROM principal` | Removes a privilege that was granted (or, in the Hive metastore, denied) | Unity Catalog and the legacy Hive metastore |
| `DENY priv ON securable TO principal` | Blocks a privilege, and wins over any grant | Only the `hive_metastore` catalog, under legacy table access control |

ABAC (attribute-based access control) DENY policies (Beta) are a separate Unity Catalog feature built on governed tags. They are not the `DENY` statement.

## Read needs three privileges, and grants flow down

- Read a table: `USE CATALOG` on the catalog + `USE SCHEMA` on the schema + `SELECT` on the table (or inherited). `SELECT` alone is not enough.
- Write: `MODIFY` (insert, update, delete) also needs `SELECT` and the two usage privileges.
- A grant on a catalog covers all current and future schemas and objects in it; a grant on a schema covers all current and future tables in it. Metastore grants do not inherit (`READ METADATA` is the exception).

```sql
-- read-only access to one gold schema for a group
GRANT USE CATALOG ON CATALOG workspace      TO analysts;
GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO analysts;
GRANT SELECT      ON SCHEMA  workspace.gold TO analysts;  -- current and future tables
SHOW GRANTS analysts ON SCHEMA workspace.gold;            -- verify
REVOKE SELECT ON SCHEMA workspace.gold FROM analysts;     -- undo (no DENY in Unity Catalog)
```

## Free Edition vs a second principal

| Works in Free Edition | Code only (needs a second principal) | Not available |
|---|---|---|
| `GRANT`, `REVOKE`, `SHOW GRANTS` on objects you own (notebook cells 1 to 6, using the built-in `account users` group), the Permissions tab in Catalog Explorer | The `analysts` and `data_engineers` groups, the pipeline service principal, signing in as a second reader (`paid_workspace_only.sql`) | `DENY` (needs legacy Hive metastore table access control; Free Edition lists legacy features as not supported, checked Dec 3, 2026) |

## Sample data only

Three fictional rows in `workspace.gold.daily_sales` (Nov 29 and Nov 30, 2026), plus `weekly_sales` created from it in cell 6. No download and no personal data. Cell 1 stops if a schema named `gold` already exists, so nothing of yours is touched. The cleanup cell revokes the practice grants and drops the practice schema.

## Checklist: before you grant or revoke

1. **Principal.** Groups for people, a service principal (by application ID) for pipelines and jobs.
2. **Securable level.** The lowest level that covers what they need: one table, or the schema now and later.
3. **Privilege.** Read is `SELECT`. Write is `MODIFY` (plus `SELECT`). Create is `CREATE TABLE` on the schema.
4. **Usage privileges.** `USE CATALOG` and `USE SCHEMA` too.
5. **Removing access.** `REVOKE` where the grant was made. `DENY` is legacy Hive metastore only.
6. **Verify.** `SHOW GRANTS` on the table, the schema and the catalog.

## Practice

1. An analyst has `SELECT` on `workspace.gold.daily_sales`, but the query fails. What is missing? **`USE CATALOG` on `workspace` and `USE SCHEMA` on `workspace.gold`.**
2. You granted `USE SCHEMA` and `SELECT` on the `gold` schema. Next week `weekly_sales` is created. Can the analysts read it? **Yes. Schema grants cover current and future tables.**
3. Legacy `hive_metastore`: a user was denied `SELECT` with `DENY`. How do you undo it? **`REVOKE SELECT ON TABLE ... FROM` the user. A `GRANT` would not work, because `DENY` wins.**

Exam-style question: analysts must read every current and future `gold` table, nothing in `silver`, and change no data, with the fewest grants. **`GRANT USE CATALOG ON CATALOG workspace` + `GRANT USE SCHEMA, SELECT ON SCHEMA workspace.gold`** (not per-table grants, not catalog-level `SELECT`, not `ALL PRIVILEGES`).

## Files

| File | What it is |
|---|---|
| `grant_revoke_deny_a17.ipynb` | The lesson notebook (authoritative) |
| `grant_revoke_deny_a17.py` | Databricks source form of the same notebook |
| `paid_workspace_only.sql` | Second-principal steps: analysts, the pipeline service principal, data_engineers, and the legacy DENY example (not runnable in single-user Free Edition) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** every output in the notebook is expected from the Databricks docs (GRANT, REVOKE, DENY, SHOW GRANTS, Manage privileges in Unity Catalog, Unity Catalog privileges reference; checked Dec 3, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
