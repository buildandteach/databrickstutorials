# Paid workspace only: a production Git folder for a team

From the Databricks docs (CI/CD with Git folders). **Not run.** Needs a workspace admin, a service principal and team permissions.

1. Choose the repository and the deployment branch (for example `main`).
2. Create or use a service principal and give it a Git credential for that repository.
3. As an admin, create a Git folder for that repo and branch outside user folders, for example `/Workspace/Production/orders-etl`.
4. **Share**: **Can Run** for project users and for the service principals that run automation; optionally **Can View** for all users. Only admins and service principals can edit.
5. Keep it in sync after each merged pull request, with external CI/CD (for example GitHub Actions) or a scheduled job:

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
p = "/Workspace/Production/orders-etl"
w.repos.update(w.workspace.get_status(p).object_id, branch="main")
```

For full CI/CD, Databricks recommends Declarative Automation Bundles (Lesson A20 Part 2).
