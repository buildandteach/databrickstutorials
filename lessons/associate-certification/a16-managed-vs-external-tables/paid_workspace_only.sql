-- Paid workspace only: needs an external location on cloud storage you connect yourself.
-- Free Edition does not support custom workspace storage locations, so none of this runs there.
-- The s3 path is an example. Use a unique directory for each table.

-- External table: a LOCATION makes it external.
CREATE TABLE workspace.vendor_raw.orders_drop (
  order_id    INT,
  customer_id INT,
  order_ts    TIMESTAMP,
  amount      DECIMAL(10,2)
)
USING CSV
OPTIONS (header 'true')
LOCATION 's3://example-vendor-drop/orders/';

-- DROP on an external table removes the metadata only. The files stay in the bucket.
DROP TABLE workspace.vendor_raw.orders_drop;

-- External Delta table to managed. Delta Lake only. Runtime 17.3 LTS or above, or serverless.
-- Needs OWNER or MANAGE on the table. Do NOT add MOVE or COPY (foreign tables only).
ALTER TABLE workspace.silver.customers_ext SET MANAGED;
DESCRIBE EXTENDED workspace.silver.customers_ext;   -- Type should now say MANAGED

-- Roll back within 14 days of the conversion. There is no SET EXTERNAL command.
ALTER TABLE workspace.silver.customers_ext UNSET MANAGED;
