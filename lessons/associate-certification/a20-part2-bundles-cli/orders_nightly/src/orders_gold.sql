-- Gold task for the orders_nightly bundle (Lesson A20 Part 2). Fictional data.
-- {{catalog}} and {{schema}} come from the sql_task parameters (bundle variables per target).
CREATE OR REPLACE TABLE {{catalog}}.{{schema}}.orders_gold AS
SELECT count(*) AS orders, sum(amount) AS revenue
FROM {{catalog}}.{{schema}}.orders_silver;
