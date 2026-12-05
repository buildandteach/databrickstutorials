# orders_nightly bundle

A Declarative Automation Bundle (formerly Databricks Asset Bundle) for the nightly orders Lakeflow Job: a `silver` notebook task, then a `gold` SQL file task on a SQL warehouse. Fictional data. **Not deployed for the video.** The YAML passes the Databricks CLI v1.30.0 bundle JSON schema; `databricks bundle validate` was not run against a workspace.

```
orders_nightly/
  databricks.yml                 # name, include, variables, dev + prod targets
  resources/orders_nightly.job.yml
  src/orders_silver.ipynb        # silver task (reads catalog + schema parameters)
  src/orders_gold.sql            # gold task ({{catalog}}.{{schema}} from the task parameters)
```

## Run it (paid workspace with a `dev` catalog and a SQL warehouse named "Dev WH")

```bash
databricks auth login --host YOUR-WORKSPACE-URL
cd orders_nightly
databricks bundle validate
databricks bundle plan -t dev
databricks bundle deploy -t dev
databricks bundle run -t dev orders_nightly
databricks bundle destroy -t dev     # removes what the bundle deployed
```

## Free Edition (unconfirmed)

Free Edition has one workspace, no `dev` catalog and one small SQL warehouse. Use the `workspace` catalog and your warehouse's ID (SQL Warehouses > your warehouse > Overview), or edit the lookup name:

```bash
databricks bundle deploy -t dev --var="catalog=workspace" --var="warehouse_id=YOUR-WAREHOUSE-ID"
databricks bundle run -t dev orders_nightly
```

Or deploy from the workspace: put this folder at the root of a Git folder, open `databricks.yml`, use the deployment panel (needs serverless compute). The schema variable (default `a20_bundle`) keeps the tables separate. Clean up with `databricks bundle destroy -t dev`, then `DROP SCHEMA workspace.a20_bundle CASCADE` only if you created it for this lesson.

Do not deploy the `prod` target from a laptop: it is meant for CI/CD from `main` as a service principal (see `../paid_workspace_only.md`). No credentials in any file.
