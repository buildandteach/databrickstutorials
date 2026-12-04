# A18 Row filters and column masks

Lesson A18 of the **Databricks Data Engineer Associate exam prep series** for **Databricks Free Edition** (single user), with second-user steps for a paid workspace.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 7, Governance and Security (15%)**:

- Understand column-level masking and row-level security to restrict data visibility based on user groups.

Video coming soon.

Previous lesson: [A17 GRANT, REVOKE and DENY](../a17-grant-revoke-deny/). Next: A19, ABAC (attribute-based access control) policies.

## On the job

- `workspace.gold.customers` (customer_id, name, email, region): analysts read every customer row, but only the `email_readers` group sees real email addresses. Everyone else sees `REDACTED`. **Column mask.**
- `workspace.gold.orders` (order_id, customer_id, region, amount): `us_analysts` see US orders, `eu_analysts` see EU orders, `sales_admins` see every row. **Row filter.**

Memory trick: **Filter drops rows. Mask hides values.**

## Row filter or column mask

| | Row filter | Column mask |
|---|---|---|
| Hides | Whole rows | The value in one column |
| Function returns | `BOOLEAN` (`FALSE` or `NULL`: row left out) | A value of the column's type |
| Attach with | `ALTER TABLE t SET ROW FILTER f ON (col)` | `ALTER TABLE t ALTER COLUMN c SET MASK f` |
| How many | One per table | One per column |
| Remove with | `ALTER TABLE t DROP ROW FILTER` | `ALTER TABLE t ALTER COLUMN c DROP MASK` |

```sql
CREATE OR REPLACE FUNCTION workspace.gold.email_mask(email STRING)
RETURNS STRING
RETURN CASE WHEN is_account_group_member('email_readers')
            THEN email ELSE 'REDACTED' END;
ALTER TABLE workspace.gold.customers
  ALTER COLUMN email SET MASK workspace.gold.email_mask;

CREATE OR REPLACE FUNCTION workspace.gold.orders_region_filter(region STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('sales_admins')
    OR (region = 'US' AND is_account_group_member('us_analysts'))
    OR (region = 'EU' AND is_account_group_member('eu_analysts'));
ALTER TABLE workspace.gold.orders
  SET ROW FILTER workspace.gold.orders_region_filter ON (region);
```

## The traps

- **A column mask never removes rows**, and a row filter cannot hide a value in a row it lets through.
- **The table owner is not exempt.** Identity checks such as `is_account_group_member()` run as the person querying, and a table-level filter or mask has no exception list. Put the groups that need full access in the function. Owners can change or drop the rule; owner-proof rules are ABAC policies (A19).
- Use `is_account_group_member()` (account-level groups), not `is_member()` (workspace-level groups only).
- **Drop the filter or mask before its function**, or the table becomes inaccessible until you drop the orphaned reference.
- Filters and masks never grant access: `USE CATALOG`, `USE SCHEMA` and `SELECT` still apply (A17).

## Filters and masks vs a dynamic view

A dynamic view is a second object (keep users off the base table). It can join and reshape data and gets full query optimization, but the docs note limited auditing and no protection against probing attacks. Row filters and column masks live on the table itself, protect every query on it, and cannot be applied to a view.

## Free Edition vs a paid workspace

| Free Edition (expected from the docs) | Paid workspace only |
|---|---|
| Create the functions, attach them with `ALTER TABLE`, query, inspect `information_schema.row_filters` / `column_masks`, drop them (notebook cells 1 to 8). Row filters and column masks are not on the Free Edition unsupported-features list (checked Dec 4, 2026). No account console, so cell 5 uses `current_user()` to let you see the US rows. | Creating the account groups and signing in as a second user to watch the filter and mask (`paid_workspace_only.sql`). |

## Sample data only

Three fictional customers and four fictional orders. No download and no personal data. Cell 1 creates `workspace.gold` only if it does not exist and stops if `customers` or `orders` already exist there. Functions are created without `OR REPLACE`, so nothing of yours is overwritten. Cell 8 cleans up.

## Checklist: filter or mask?

1. **Rows.** Only some records? Row filter that returns `BOOLEAN`.
2. **Columns.** Every record, but not a sensitive value? Column mask.
3. **Who.** Which group sees everything? Put it in the function (include owners or engineers who test).
4. **Access first.** Filters and masks restrict; they never grant.
5. **Scale.** Same rule across many tables? ABAC policies (A19).
6. **Verify and clean up.** Query as each group; drop the filter or mask before its function.

## Practice

1. Every customer row, but only `email_readers` see real emails. Row filter or column mask? **Column mask on `email`.**
2. Which statement attaches a mask to `customers.email`? **`ALTER TABLE workspace.gold.customers ALTER COLUMN email SET MASK workspace.gold.email_mask`.**
3. Before dropping the function attached as the row filter on `orders`? **`ALTER TABLE workspace.gold.orders DROP ROW FILTER`.**

Exam-style question: the owner of `orders`, not in `sales_admins`, attaches a filter that returns `is_account_group_member('sales_admins') OR region = 'EU'`. What does their `SELECT *` return? **Only the EU rows. Owners are not exempt.**

## Files

| File | What it is |
|---|---|
| `row_filters_column_masks_a18.ipynb` | The lesson notebook (authoritative) |
| `row_filters_column_masks_a18.py` | Databricks source form of the same notebook |
| `paid_workspace_only.sql` | Paid workspace only: account groups, grants and the second-user test (not runnable in single-user Free Edition) |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** every output in the notebook is expected from the Databricks docs (Row filters and column masks; Manually apply row filters and column masks; ROW FILTER and Column mask clauses; is_account_group_member; When to use ABAC vs table-level row filters and column masks; Free Edition limitations; checked Dec 4, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
