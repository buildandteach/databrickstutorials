-- Lesson A18 · Row filters and column masks · PAID WORKSPACE ONLY (second principal / account groups)
-- These steps need account-level groups (email_readers, us_analysts, eu_analysts, sales_admins) and a second user to sign in as.
-- A single-user Databricks Free Edition workspace has no account console, so it may not have them.
-- From the Databricks docs (Row filters and column masks; Manually apply row filters and column masks; checked Dec 4, 2026). Not run for the video.
-- Run the notebook cells 1 to 4 first (tables, email_mask, orders_region_filter attached).

-- 1. Account console (account admin): create the groups and add a test user to us_analysts.

-- 2. Filters and masks never grant access. Give the analysts read access first (Lesson A17):
GRANT USE CATALOG ON CATALOG workspace TO `us_analysts`;
GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO `us_analysts`;
GRANT SELECT      ON TABLE   workspace.gold.orders TO `us_analysts`;
GRANT SELECT      ON TABLE   workspace.gold.customers TO `us_analysts`;

-- 3. Sign in as the test user (member of us_analysts only) and run:
SELECT region, count(*) FROM workspace.gold.orders GROUP BY region;
-- expected (docs): only the US group
SELECT customer_id, email FROM workspace.gold.customers;
-- expected (docs): every customer row, email = 'REDACTED' (not in email_readers)

-- 4. Add the test user to email_readers, run the customers query again:
-- expected (docs): real email addresses

-- 5. Let your data engineers test their own work: add their group to the function
--    (the table owner is NOT exempt from a table-level filter or mask).
CREATE OR REPLACE FUNCTION workspace.gold.orders_region_filter(region STRING)
RETURNS BOOLEAN
RETURN is_account_group_member('sales_admins')
    OR is_account_group_member('data_engineers')
    OR (region = 'US' AND is_account_group_member('us_analysts'))
    OR (region = 'EU' AND is_account_group_member('eu_analysts'));

-- 6. Undo the grants
REVOKE SELECT ON TABLE workspace.gold.orders FROM `us_analysts`;
REVOKE SELECT ON TABLE workspace.gold.customers FROM `us_analysts`;
