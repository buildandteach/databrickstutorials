# Row Filter or Column Mask? Filter Rows, Mask Values (Unity Catalog)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A18, Row filters and column masks](../../lessons/associate-certification/a18-row-filters-column-masks/) in the Databricks Data Engineer Associate Series. Exam guide Section 7, Governance and Security.

A row filter is a SQL user-defined function (UDF) that returns `BOOLEAN` for each row; rows where it returns `FALSE` or `NULL` are left out ([ROW FILTER clause](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-row-filter)). A column mask is a SQL UDF that returns the real or a masked value for one column, and every row still comes back ([Column mask clause](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-column-mask)).

A18 exam-style question: `us_analysts` should see only US rows of `workspace.gold.orders`, and a teammate puts a column mask on `region`. Do they now see only US rows? No. A mask changes values, not rows. Answer: add a row filter.

```sql
-- Row filter: hide rows
CREATE FUNCTION workspace.gold.orders_region_filter(region STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('sales_admins')
    OR (region = 'US' AND is_account_group_member('us_analysts'))
    OR (region = 'EU' AND is_account_group_member('eu_analysts'));
ALTER TABLE workspace.gold.orders
  SET ROW FILTER workspace.gold.orders_region_filter ON (region);

-- Column mask: hide a value
CREATE FUNCTION workspace.gold.email_mask(email STRING)
RETURNS STRING
RETURN CASE WHEN is_account_group_member('email_readers') THEN email ELSE 'REDACTED' END;
ALTER TABLE workspace.gold.customers
  ALTER COLUMN email SET MASK workspace.gold.email_mask;
```

The table owner is not exempt: the function decides what every user sees, including the owner. Check groups with `is_account_group_member()` (account level), not `is_member()` (workspace level). Filters and masks never grant access; users still need `USE CATALOG`, `USE SCHEMA` and `SELECT` ([Manually apply row filters and column masks](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/manually-apply)).

Free Edition: row filters and column masks are not on the [Free Edition unsupported list](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations), but a single-user workspace cannot fully test group-based rules.

## Memory trick

Filter drops rows. Mask hides values.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
