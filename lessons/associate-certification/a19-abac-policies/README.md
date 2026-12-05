# A19 ABAC policies

Lesson A19 of the **Databricks Data Engineer Associate exam prep series**: attribute-based access control (ABAC) policies and governed tags in Unity Catalog, for **Databricks Free Edition** (single user, unconfirmed, see below), with paid-workspace steps in a separate file.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 7, Governance and Security (15%)**:

- Understand Unity Catalog ABAC policies to centrally control row-level filtering and column masking for sensitive data.

Video coming soon.

Previous lesson: [A18 Row filters and column masks](../a18-row-filters-column-masks/). Next: A20, Git folders and Declarative Automation Bundles (part 1).

## On the job

The Lesson A18 retail data in `workspace.gold`. `orders` and `customers` both have a `region` column; `us_analysts` see US rows, `eu_analysts` see EU rows, `sales_admins` see every row. Only `email_readers` see real email addresses. Instead of one filter and one mask per table, tag the columns with governed tags and write **two schema-level policies** that cover every matching table, including future ones.

Memory trick: **Tag the data, write the rule once. Tables inherit tags; columns never do.**

```sql
CREATE GOVERNED TAG pii VALUES ('email');
CREATE GOVERNED TAG geo VALUES ('region');

ALTER TABLE workspace.gold.orders    ALTER COLUMN region SET TAGS ('geo' = 'region');
ALTER TABLE workspace.gold.customers ALTER COLUMN region SET TAGS ('geo' = 'region');
ALTER TABLE workspace.gold.customers ALTER COLUMN email  SET TAGS ('pii' = 'email');

-- drop the A18 table-level rules first (a table rule + a policy with a different function = error)
ALTER TABLE workspace.gold.orders DROP ROW FILTER;
ALTER TABLE workspace.gold.customers ALTER COLUMN email DROP MASK;

CREATE POLICY gold_region_filter
ON SCHEMA workspace.gold
ROW FILTER workspace.gold.orders_region_filter
TO `account users`
FOR TABLES
MATCH COLUMNS has_tag_value('geo', 'region') AS rgn
USING COLUMNS (rgn);

CREATE POLICY gold_email_mask
ON SCHEMA workspace.gold
COLUMN MASK workspace.gold.email_mask
TO `account users`
FOR TABLES
MATCH COLUMNS has_tag_value('pii', 'email') AS em
ON COLUMN em;

SHOW EFFECTIVE POLICIES ON TABLE workspace.gold.customers;
```

## Table-level rule (A18) or ABAC policy (A19)?

| | Table-level filter or mask (A18) | ABAC policy (A19) |
|---|---|---|
| Attach with | `ALTER TABLE ... SET ROW FILTER` / `ALTER COLUMN ... SET MASK` | `CREATE POLICY ... ON CATALOG / SCHEMA / TABLE` |
| Covers | One table (one column) | Every matching table in scope |
| Finds targets by | The names you give | Governed tags (`has_tag()`, `has_tag_value()`) |
| New tables | One by one | Covered once tagged |
| Table owner can remove it? | Yes | No, if set at a higher level |

Choose ABAC when the same kind of data is in many tables (now or later), or when table owners must not be able to remove the rule. Neither grants access: `USE CATALOG`, `USE SCHEMA` and `SELECT` still apply (A17).

## The traps

- **Columns never inherit tags.** Catalog and schema tags inherit to tables; `WHEN` sees them. `MATCH COLUMNS` sees only tags set directly on the column.
- **Who can create a policy:** `MANAGE` on the object, or ownership, plus `EXECUTE` on the user-defined function (UDF).
- **One distinct filter per table, one distinct mask per column** for a user. Different functions = error.
- **Never delete a governed tag a policy uses**: queries in its scope fail.
- **DENY policy (Beta) is not the DENY statement.** The `DENY` statement is legacy Hive metastore (A17). An ABAC DENY policy denies only `MANAGE ACCESS CONTROL` on tag-matched objects, beats any grant including ownership, and needs Databricks Runtime 18 LTS or above for SQL.

## Free Edition vs a paid workspace

| Free Edition (expected from the docs, UNCONFIRMED) | Paid workspace only |
|---|---|
| Governed tags, column tags, the two schema policies, `SHOW EFFECTIVE POLICIES`, exempting yourself with `EXCEPT` (notebook cells 1 to 9). ABAC and governed tags are not on the Free Edition unsupported-features list and serverless compute meets the ABAC compute requirement (checked Dec 5, 2026), but the docs do not say outright that ABAC works on Free Edition and the notebook was not run there. `CREATE GOVERNED TAG` needs Databricks SQL or Runtime 18.1+; otherwise use Catalog Explorer. | Account groups and testing as a second user; ABAC DENY policies (Beta); metastore-level policies (Beta); identity attributes (Beta, account console Previews). See `paid_workspace_only.sql`. |

## Sample data only

Two fictional customers and two fictional orders. No download and no personal data. Cell 1 creates `workspace.gold` only if it does not exist and stops if `customers` or `orders` already exist there. Functions and policies are created without `OR REPLACE` (cell 8 replaces only the policy the notebook created). Cell 4 records the governed tags it created, and cell 9 drops only those.

## Checklist: ABAC policy or one-table rule?

1. **Tag.** Same kind of data in more than one table? Governed tag, on the columns.
2. **Policy scope.** Highest level where the rule is always true.
3. **Inheritance.** `WHEN` picks tables; columns never inherit.
4. **Who.** `TO` restricted; `EXCEPT` trusted identities and pipeline owners.
5. **Ownership.** Owners must not remove the rule? ABAC.
6. **Conflicts and compute.** Drop conflicting table-level rules; serverless or Runtime 16.4+.
7. **Verify.** `SHOW EFFECTIVE POLICIES`, then query as each group.

## Practice

1. Besides `EXECUTE`, which privilege lets you create a row filter policy `ON SCHEMA workspace.gold`? **`MANAGE` on the schema, or ownership.**
2. A catalog mask policy matches `pii = email`; a new schema and table with a tagged `email` column appear. **Masked automatically.**
3. A table-level mask (`f1`) and a policy (`f2`) on the same column for the same user? **An error.**

Opening question: the table is tagged `pii = email` but its column is not. What does an analyst outside `email_readers` see? **The real emails. Columns never inherit table tags.**

## Files

| File | What it is |
|---|---|
| `abac_policies_a19.ipynb` | The lesson notebook (authoritative) |
| `abac_policies_a19.py` | Databricks source form of the same notebook |
| `paid_workspace_only.sql` | Paid workspace only: account groups, second-user test, DENY policy (Beta). Not runnable in single-user Free Edition |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** every output in the notebook is expected from the Databricks docs (ABAC overview, core concepts, policies, requirements and limitations, CREATE POLICY, ABAC DENY policies, SHOW POLICIES, DROP POLICY, When to use ABAC vs table-level row filters and column masks, governed tags, CREATE GOVERNED TAG, Free Edition limitations; checked Dec 5, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
