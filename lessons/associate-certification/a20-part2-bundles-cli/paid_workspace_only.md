# Paid workspace only: prod in its own workspace

From the Databricks docs (deployment modes, run_as, permissions). **Not run.** Placeholders only, no secrets.

```yaml
targets:
  prod:
    mode: production
    git:
      branch: main
    workspace:
      host: https://PROD-WORKSPACE-URL
    run_as:
      service_principal_name: "APPLICATION-ID"
    permissions:
      - level: CAN_VIEW
        group_name: data-engineers
```

Typical CI/CD (for example GitHub Actions): on a pull request run `databricks bundle validate -t prod` and `databricks bundle plan -t prod`; on merge into `main`, authenticate as a service principal and run `databricks bundle deploy -t prod`. The docs: you cannot deploy to another workspace from the workspace bundle editor; use the CLI in a CI/CD workflow.
