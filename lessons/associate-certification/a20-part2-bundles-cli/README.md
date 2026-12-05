# A20 Part 2 Declarative Automation Bundles and the Databricks CLI

Lesson A20 Part 2 of the **Databricks Data Engineer Associate exam prep series**: Declarative Automation Bundles (formerly Databricks Asset Bundles) and the Databricks CLI. Describe the nightly orders Lakeflow Job as files, then validate, plan, deploy and run the same code in dev and prod.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 5, Implementing CI/CD (10%)**:

- Understand environment-specific configuration using bundle variables and overrides while promoting the same codebase across dev, test, and prod targets.
- Deploy Declarative Automation Bundles to package, configure, and promote Lakeflow Jobs, Lakeflow pipelines, and other workspace assets.
- Understand the Databricks CLI to validate, deploy, and manage bundles in automated CI/CD workflows.

Video coming soon.

Previous lesson: [A20 Part 1 Git folders](../a20-part1-git-folders/). Next: A21, troubleshooting and optimization.

## On the job

The nightly orders job from Lesson A13 becomes one bundle, `orders_nightly/`, with a `dev` target (development mode, default) and a `prod` target (production mode, branch `main`). Only the catalog and the SQL warehouse change. See [`orders_nightly/README.md`](orders_nightly/README.md).

Memory trick: **Variables at deploy. Parameters at run.** Lifecycle: **validate, plan, deploy, run.**

## The smallest useful databricks.yml

```yaml
bundle:
  name: orders_nightly
include:
  - resources/*.yml
variables:
  catalog:
    default: dev
targets:
  dev:  {mode: development, default: true}
  prod: {mode: production, variables: {catalog: prod}}
```

## Variable precedence (first match wins)

1. `--var="catalog=qa"` on the command
2. `BUNDLE_VAR_catalog` environment variable
3. `.databricks/bundle/TARGET/variable-overrides.json`
4. `targets.NAME.variables`
5. `variables.NAME.default`

Bundle variables are **deployment-time**. For a one-off run value use job parameters: `databricks bundle run --params key=value`.

## Deployment modes

| development | production |
|---|---|
| Names prefixed `[dev yourname]`, schedules and triggers paused, concurrent runs, no deployment lock | Checks the Git branch, no cluster overrides, `run_as` a service principal recommended |

## Free Edition vs a paid workspace

| Free Edition (expected from the docs, UNCONFIRMED) | Paid workspace only |
|---|---|
| Bundle in a Git folder, deploy from the workspace (serverless compute), or the CLI with `--var="catalog=workspace"` and your warehouse ID; run the notebook cells. One workspace and one small warehouse, so dev and prod can only be simulated with a schema variable. | A prod target in its own workspace, `run_as` a service principal, team permissions, CI/CD deploy on merge. See `paid_workspace_only.md`. |

## Sample data only

Three fictional orders. The lesson notebook creates its schema only if it is missing; cell 3 shows the rows, then drops `orders_silver` and drops the schema only if the notebook created it. The bundle's `src/orders_silver.ipynb` has no cleanup, so the gold task can read the table; remove it with `bundle destroy` plus the schema drop in `orders_nightly/README.md`.

## Checklist: bundle targets

1. One `databricks.yml`, at the bundle root.
2. Variables for anything that changes per target (catalog, warehouse), with lookups instead of IDs.
3. `dev`: development mode, default.
4. `prod`: production mode, branch `main`.
5. `validate` + `plan` on every pull request.
6. `deploy -t prod` from CI/CD as a service principal. No secrets in YAML.

## Practice

1. Which bundle command shows the changes a deploy would make, without making them? **`databricks bundle plan`.**
2. You pass `--var catalog=qa` to `bundle run`. Does the already deployed job use `qa`? **No: variables resolve at deploy; redeploy or use `--params`.**
3. How many `databricks.yml` files does a bundle have, and where? **Exactly one, at the root.**

Exam-style question: dev target in development mode, the job has a daily schedule, you deploy to dev. **B: deployed with a dev prefix and the schedule paused.**

Opening question: default `dev`, prod target sets `prod`, you run `bundle deploy -t prod --var="catalog=qa"`. **C: `qa` (`--var` wins).**

## Files

| File | What it is |
|---|---|
| `orders_nightly/` | The bundle: `databricks.yml`, `resources/orders_nightly.job.yml`, `src/` |
| `bundles_cli_a20_part2.ipynb` | Lesson notebook (authoritative; same code as the silver task) |
| `bundles_cli_a20_part2.py` | Databricks source form of the same notebook |
| `paid_workspace_only.md` | Prod in its own workspace (service principal, permissions, CI/CD). Not run |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

The bundle YAML passes the JSON schema from Databricks CLI v1.30.0 (`databricks bundle schema`, 0 errors). Notebook code cells compile as Python. **Nothing was deployed or run on Databricks**; `bundle validate` was not run against a workspace. Behavior is expected from the Databricks docs (Declarative Automation Bundles, configuration, variables, deployment modes, resources, bundles in the workspace, CLI install, authentication and bundle commands, CI/CD, Free Edition limitations; fetched Dec 5, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
