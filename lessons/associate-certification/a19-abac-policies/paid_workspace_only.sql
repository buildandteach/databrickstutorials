-- Lesson A19 · Attribute-based access control (ABAC) policies · PAID WORKSPACE ONLY
-- These steps need account-level groups, a second user to sign in as, Beta features, or the account console.
-- A single-user Databricks Free Edition workspace has no account console or account-level APIs, so it may not have them.
-- From the Databricks docs (ABAC pages, ABAC DENY policies (Beta), Metastore-level ABAC policies (Beta), CREATE POLICY;
-- checked Dec 5, 2026). NOT run for the video. Every "expected" line is from the docs.
-- Run the notebook cells 1 to 6 first (tables, functions, governed tags, column tags, the two schema policies).

-- 1. Account console (account admin): create the groups us_analysts, eu_analysts, sales_admins, email_readers,
--    and add a test user to us_analysts only.

-- 2. Policies never grant access. Give the analysts read access first (Lesson A17):
GRANT USE CATALOG ON CATALOG workspace TO `us_analysts`;
GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO `us_analysts`;
GRANT SELECT      ON SCHEMA  workspace.gold TO `us_analysts`;

-- 3. Sign in as the test user and run:
SELECT region, count(*) FROM workspace.gold.orders GROUP BY region;
-- expected (docs): only the US group
SELECT region, count(*) FROM workspace.gold.customers GROUP BY region;
-- expected (docs): only the US group (the same row filter policy covers both tables)
SELECT customer_id, email FROM workspace.gold.customers;
-- expected (docs): email = 'REDACTED' (not in email_readers)

-- 4. A new table is covered once its column is tagged, with no new policy:
CREATE TABLE workspace.gold.returns (return_id INT, region STRING);
INSERT INTO workspace.gold.returns VALUES (1, 'US'), (2, 'EU');
ALTER TABLE workspace.gold.returns ALTER COLUMN region SET TAGS ('geo' = 'region');
-- as the test user (after a few minutes for the tag to take effect):
SELECT * FROM workspace.gold.returns;
-- expected (docs): only return 1 (US)

-- 5. Exempt trusted identities, such as the pipeline owner or an extract, transform, load (ETL) service principal:
CREATE OR REPLACE POLICY gold_region_filter
ON SCHEMA workspace.gold
ROW FILTER workspace.gold.orders_region_filter
TO `account users`
EXCEPT `etl_service_principals`
FOR TABLES
MATCH COLUMNS has_tag_value('geo', 'region') AS rgn
USING COLUMNS (rgn);

-- 6. ABAC DENY policy (Beta). Denies MANAGE ACCESS CONTROL (grant, revoke, transfer ownership, manage policies)
--    on tables tagged pii, to everyone except data_admins. Wins over any grant, including ownership.
--    Metastore admins are always exempt. SQL needs Databricks Runtime 18 LTS or above (on SQL warehouses,
--    support depends on the release channel). This is NOT the legacy Hive metastore DENY statement (Lesson A17).
CREATE POLICY deny_mac_pii_tables
ON CATALOG workspace
COMMENT 'Only data_admins manage access on PII tables'
TO `account users`
EXCEPT `data_admins`
DENY MANAGE ACCESS CONTROL
FOR TABLES
WHEN has_tag('pii');
-- Note: WHEN matches TABLE tags (set on the table or inherited from the schema or catalog), not column tags.
-- Tag the table for this example:  ALTER TABLE workspace.gold.customers SET TAGS ('pii' = 'email');
DROP POLICY deny_mac_pii_tables ON CATALOG workspace;

-- 7. Metastore-level policies (Beta) need a metastore admin and, in SQL, Databricks Runtime 19 or above.
--    Not shown here. Identity attributes in policy conditions (Beta) need an account admin to turn on
--    the preview from the account console Previews page.

-- 8. Undo
DROP TABLE IF EXISTS workspace.gold.returns;
REVOKE SELECT ON SCHEMA workspace.gold FROM `us_analysts`;
-- then run notebook cell 9 (cleanup)
