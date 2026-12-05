# Databricks notebook source
# MAGIC %md
# MAGIC # Declarative Automation Bundles (formerly Databricks Asset Bundles) and the Databricks CLI
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A20 Part 2 · Exam guide (Aug 2026) Section 5, Implementing CI/CD (10%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. This notebook is the **silver task** of the `orders_nightly` bundle in this folder (`orders_nightly/`), plus a cleanup cell for practice runs.
# MAGIC
# MAGIC Objectives covered:
# MAGIC - Understand environment-specific configuration using Declarative Automation Bundle variables and overrides while promoting the same codebase across dev, test, and prod targets.
# MAGIC - Deploy Declarative Automation Bundles to package, configure, and promote Lakeflow Jobs, Lakeflow pipelines, and other workspace assets.
# MAGIC - Understand the Databricks CLI to validate, deploy, and manage bundles in automated CI/CD workflows.
# MAGIC
# MAGIC On the job: the nightly orders job from Lesson A13 as one bundle. `dev` and `prod` targets use the same notebook, SQL and job; only the catalog and the SQL warehouse change (variables, with a `lookup` for the warehouse instead of a hard-coded ID).
# MAGIC
# MAGIC Memory trick: **Variables at deploy. Parameters at run.** Lifecycle: **validate, plan, deploy, run.**
# MAGIC
# MAGIC **Free Edition status (unconfirmed):** the docs say bundles in the workspace need a Git folder, workspace files and serverless compute, and Free Edition is serverless-only with one workspace and one 2X-Small SQL warehouse. I did not deploy this bundle to Free Edition (or anywhere) and did not confirm live that the Databricks CLI can authenticate to a Free Edition workspace. In Free Edition, keep one catalog (`workspace`), point both warehouse lookups at your one warehouse, and separate dev and prod with the `schema` variable, for example: `databricks bundle deploy -t dev --var="catalog=workspace"`.
# MAGIC
# MAGIC Checked offline: `databricks.yml` and `resources/orders_nightly.job.yml` pass the JSON schema printed by Databricks CLI v1.30.0 (`databricks bundle schema`). `databricks bundle validate` was **not** run against a workspace.
# MAGIC
# MAGIC Observed vs expected: every output quoted below is **expected** from the Databricks docs (What are Declarative Automation Bundles?; Declarative Automation Bundles configuration; configuration reference; Substitutions and variables; Override with target settings; Deployment modes; bundle command group; Databricks CLI; Authentication for the Databricks CLI; Collaborate on bundles in the workspace; job task types; Free Edition limitations (all fetched Dec 5, 2026)). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## The CLI lifecycle (run in a terminal, not in this notebook)
# MAGIC ```bash
# MAGIC databricks --version                       # 0.218.0 or above (1.0+ is GA)
# MAGIC databricks auth login --host YOUR-WORKSPACE-URL   # OAuth U2M, saves a profile
# MAGIC cd orders_nightly
# MAGIC databricks bundle validate                 # syntax + schema; prints name, target, path, "Validation OK!"
# MAGIC databricks bundle plan -t dev              # preview changes, no changes made
# MAGIC databricks bundle deploy -t dev            # uploads files, creates "[dev you] orders_nightly", schedule PAUSED
# MAGIC databricks bundle run -t dev orders_nightly
# MAGIC databricks bundle summary -t dev
# MAGIC databricks bundle destroy -t dev           # permanently deletes what the bundle deployed
# MAGIC ```
# MAGIC Variable precedence (first match wins): `--var`, then `BUNDLE_VAR_` environment variables, then `.databricks/bundle/TARGET/variable-overrides.json`, then `variables` inside the target, then the top-level `default`.
# MAGIC
# MAGIC Exam trap: bundle variables are **deployment-time**. `--var` at `bundle run` does not change an already-deployed job; use job parameters (`databricks bundle run --params key=value`) for per-run values.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 1: parameters from the bundle
# MAGIC When the job runs, `catalog` and `schema` come from `base_parameters` (`${var.catalog}`, `${var.schema}`). Run on its own, the defaults are used.

# COMMAND ----------

dbutils.widgets.text("catalog", "workspace")
dbutils.widgets.text("schema", "a20_bundle_dev")
cat = dbutils.widgets.get("catalog")
sch = dbutils.widgets.get("schema")
print("writing to", f"{cat}.{sch}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 2: guarded schema and fictional orders
# MAGIC Creates the schema only if it does not exist, then three fictional orders (`CREATE TABLE IF NOT EXISTS`).

# COMMAND ----------

made = sch not in [r[0] for r in
    spark.sql(f"SHOW SCHEMAS IN {cat}").collect()]
if made:
    spark.sql(f"CREATE SCHEMA {cat}.{sch}")
spark.sql(f"""CREATE TABLE IF NOT EXISTS
  {cat}.{sch}.orders_silver AS SELECT * FROM VALUES
  (101, 64.50), (102, 43.00), (103, 12.25)
  AS t(order_id, amount)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: check, then clean up
# MAGIC Expected: 3 rows. Run the cleanup lines only after `databricks bundle destroy -t dev` (or when practicing without the bundle). They drop the table, and the schema only if cell 2 created it.
# MAGIC
# MAGIC ## Development vs production mode (docs)
# MAGIC | `mode: development` | `mode: production` |
# MAGIC |---|---|
# MAGIC | Names prefixed `[dev yourname]`, jobs and pipelines tagged `dev` | Checks the current Git branch equals the target's `git.branch` (override with `--force`) |
# MAGIC | Schedules and triggers paused | Pipelines must be `development: false` |
# MAGIC | Concurrent runs allowed, deployment lock off | No cluster overrides (`--cluster-id`) |
# MAGIC | `--cluster-id` override allowed | Recommended: `run_as` a service principal |
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC The `dev` target uses `mode: development` and the job has a daily schedule (no `pause_status: UNPAUSED`). You run `databricks bundle deploy -t dev`. What happens?
# MAGIC - A) The job runs daily in dev
# MAGIC - B) It is deployed with a `[dev yourname]` prefix and the schedule is paused
# MAGIC - C) The deploy fails because dev cannot have schedules
# MAGIC - D) The schedule is deleted
# MAGIC
# MAGIC Answer: **B.**
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Which bundle command shows the changes a deploy would make, without making them?
# MAGIC 2. You pass `--var="catalog=qa"` to `bundle run`. Does the already-deployed job use `qa`?
# MAGIC 3. How many `databricks.yml` files can a bundle have, and where?
# MAGIC
# MAGIC Solution: 1) `databricks bundle plan`. 2) No; bundle variables are deploy-time. Redeploy, or use job parameters with `--params`. 3) Exactly one, at the bundle root.
# MAGIC
# MAGIC Opening question: default `dev`, prod target `prod`, `deploy -t prod --var="catalog=qa"`: the job uses **`qa`** (C), because `--var` wins.
# MAGIC
# MAGIC Previous: A20 Part 1, Git folders. Next: A21, troubleshooting and optimization.

# COMMAND ----------

display(spark.table(f"{cat}.{sch}.orders_silver"))
# expected: 3 rows

# cleanup (run after: databricks bundle destroy -t dev)
spark.sql(f"DROP TABLE IF EXISTS {cat}.{sch}.orders_silver")
if made:
    spark.sql(f"DROP SCHEMA {cat}.{sch}")
