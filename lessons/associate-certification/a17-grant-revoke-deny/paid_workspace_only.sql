-- Lesson A17 · GRANT, REVOKE and DENY · second-principal steps
-- These need principals that a single-user Databricks Free Edition workspace may not have:
-- the analysts and data_engineers groups, and the pipeline's service principal.
-- Run them in a workspace where those principals exist (from the Databricks docs, checked Dec 3, 2026). Not run for the video.

-- Analysts: read gold, nothing else
GRANT USE CATALOG ON CATALOG workspace TO analysts;
GRANT USE SCHEMA  ON SCHEMA  workspace.gold TO analysts;
GRANT SELECT      ON TABLE   workspace.gold.daily_sales TO analysts;
-- every gold table, now and later (replaces the table grant above):
GRANT SELECT ON SCHEMA workspace.gold TO analysts;

-- Pipeline service principal: named by its application ID, in backticks. Placeholder below, copy the real one.
GRANT USE CATALOG ON CATALOG workspace TO `00000000-0000-0000-0000-000000000000`;
GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA workspace.silver TO `00000000-0000-0000-0000-000000000000`;
GRANT USE SCHEMA, SELECT, MODIFY, CREATE TABLE ON SCHEMA workspace.gold   TO `00000000-0000-0000-0000-000000000000`;
-- The creator of an object owns it. To make a group own a gold table:
-- ALTER TABLE workspace.gold.daily_sales OWNER TO `data_platform_admins`;

-- Take back write access from people (granted on the schema during development)
SHOW GRANTS data_engineers ON SCHEMA workspace.gold;
REVOKE MODIFY ON SCHEMA workspace.gold FROM data_engineers;   -- no DENY in Unity Catalog; safe to rerun

-- Verify as a second principal: sign in as a member of analysts and run
SELECT * FROM workspace.gold.daily_sales;    -- works
SELECT * FROM workspace.silver.orders;       -- fails: no USE SCHEMA / SELECT on silver

-- Legacy only: DENY works on hive_metastore objects under legacy table access control, never in Unity Catalog.
-- DENY SELECT ON TABLE hive_metastore.default.some_table TO `contractors`;
-- REVOKE SELECT ON TABLE hive_metastore.default.some_table FROM `contractors`;   -- undoes the DENY
