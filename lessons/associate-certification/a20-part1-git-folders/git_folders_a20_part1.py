# Databricks notebook source
# MAGIC %md
# MAGIC # Git folders (formerly Repos): branch, commit, push, pull request
# MAGIC **Databricks Data Engineer Associate exam prep · Lesson A20 Part 1 · Exam guide (Aug 2026) Section 5, Implementing CI/CD (10%)**
# MAGIC
# MAGIC Python notebook for Databricks Free Edition (serverless compute). Fictional data only. No downloads or packages.
# MAGIC
# MAGIC Objective covered:
# MAGIC - Manage your code development workflow within the Databricks workspace UI, including creating and switching between branches in Databricks Git folders (formerly Databricks Repos), committing and pushing changes, and creating pull requests.
# MAGIC
# MAGIC On the job: your team's `orders-etl` repo has an `orders_silver` notebook. Task: drop orders with `amount <= 0`. Rule: nobody pushes straight to `main`. Plan: branch, edit, **Commit & Push**, open a pull request **in your Git provider**, review, merge, then switch to `main` and **Pull**.
# MAGIC
# MAGIC Memory trick: **Own folder, own branch, PR in the provider.**
# MAGIC
# MAGIC **How to use this notebook:** fork or create a small GitHub repo, link GitHub (user icon > **Settings** > **Linked accounts**, the Databricks GitHub app is recommended), clone it with **Create** > **Git folder** under your user folder, and put this notebook inside that Git folder. Then run cells 1 to 4 on `main`, create the branch, edit cell 4, run it again, and **Commit & Push**.
# MAGIC
# MAGIC **Free Edition status (unconfirmed):** Git folders are not on the Free Edition unsupported-features list. You need a Git provider account (for example a free GitHub account). Free Edition restricts outbound internet access to a limited set of trusted domains; I did not confirm live that a Free Edition workspace reaches GitHub. The Git CLI for Git folders is a Public Preview that workspace admins enable on the **Previews** page. Production Git folders, service principals and team permissions are shown as concepts only (see `paid_workspace_only.md`).
# MAGIC
# MAGIC Safety: cell 3 creates `workspace.a20_git` only if it does not exist and stops with an error if `bronze_orders` already exists. Cell 5 drops only what cell 3 created. The Git folder itself is not deleted.
# MAGIC
# MAGIC Observed vs expected: nothing in this notebook was run on Databricks for the video. Every output quoted below is **expected** from the Databricks docs (Databricks Git folders; Git folders concepts; Create and manage Git folders; Configure Git integration for Git folders; Connect your Git provider to Databricks; Git folder limits and reference; What happened to Databricks Repos?; CI/CD with Git folders; Use Git with Lakeflow Jobs; Free Edition limitations (all fetched Dec 5, 2026)). Independent study material; not affiliated with Databricks; no exam guarantee.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Where does each step happen? (the exam trap)
# MAGIC | In Databricks (Git dialog) | In your Git provider |
# MAGIC |---|---|
# MAGIC | Create a branch (**Create Branch**, choose the base branch) | Open the pull request |
# MAGIC | Switch branches (branch dropdown) | Review and approve it |
# MAGIC | **Commit & Push** (commit message required) | Merge it into `main` |
# MAGIC | **Pull** | Delete the branch |
# MAGIC | Merge, rebase, reset (kebab menu), resolve conflicts | |
# MAGIC
# MAGIC Docs: "If you don't have permission to commit to the default branch, create a new branch and use your Git provider's interface to create a pull request and merge it into the default branch." 

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cells 1 and 2: which Git folder and branch am I on?
# MAGIC Uses the Databricks SDK (preinstalled on serverless) to read this notebook's path, walk up to the Git folder, and print the repo URL, current branch and commit. Expected (docs): your repo URL, `main`, and a commit hash; after you switch, the new branch name. Outside a Git folder it prints `Not inside a Git folder`. Note: the docs say Git folders with Git CLI access are not returned by the deprecated List Repos API; `repos.get` by ID is used here (not run live).

# COMMAND ----------

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
ctx = dbutils.notebook.entry_point.getDbutils() \
    .notebook().getContext()
path = ctx.notebookPath().get()
print("notebook:", path)

# COMMAND ----------

repo = None
parts = path.split("/")
for i in range(len(parts) - 1, 1, -1):
    st = w.workspace.get_status("/".join(parts[:i]))
    if str(st.object_type).endswith("REPO"):
        repo = w.repos.get(st.object_id)
        break
if repo:
    print(repo.url, repo.branch, (repo.head_commit_id or '')[:8])
else:
    print("Not inside a Git folder")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 3: practice schema and fictional orders
# MAGIC Four fictional orders: a duplicate of order 101, a zero amount and a negative amount.

# COMMAND ----------

made = "a20_git" not in [r[0] for r in
    spark.sql("SHOW SCHEMAS IN workspace").collect()]
if made:
    spark.sql("CREATE SCHEMA workspace.a20_git")
spark.sql("""CREATE TABLE workspace.a20_git.bronze_orders
  AS SELECT * FROM VALUES
  (101, 64.50), (101, 64.50), (102, 0.00), (103, -5.00)
  AS t(order_id, amount)""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Cell 4: the change you commit
# MAGIC On `main` (before your edit) this cell only had `dropDuplicates`, so it returned 3 rows (101, 102 with 0.00, 103 with -5.00). On your feature branch you add `.filter("amount > 0")`. Expected after the edit: 1 row, order 101.
# MAGIC
# MAGIC Then open the Git dialog (the branch name next to the notebook title): the change is highlighted as a diff. Type a commit message such as `Drop orders with amount <= 0` and click **Commit & Push**. Open the pull request in GitHub (base `main`, compare your branch), review, merge, then in Databricks switch to `main` and click **Pull**. Pulling clears the notebook state (cell outputs).

# COMMAND ----------

silver = (spark.table("workspace.a20_git.bronze_orders")
          .filter("amount > 0")
          .dropDuplicates(["order_id"]))
display(silver)
# main branch (before): 3 rows, incl. 0 and -5
# feature branch (after): 1 row, order 101

# COMMAND ----------

# MAGIC %md
# MAGIC ## Merge, rebase or reset?
# MAGIC | Action | What it does (docs) | Use it when |
# MAGIC |---|---|---|
# MAGIC | **Merge** | `git merge`, keeps history, no force push; pushes if there is no conflict | Default. Recommended for Git beginners |
# MAGIC | **Rebase** | `git rebase`, then `git commit` and `git push --force`; rewrites history | You know your collaborators can handle rewritten history |
# MAGIC | **Reset** | `git reset --hard` plus `git push --force` | You accept losing commits on the local AND remote branch |
# MAGIC
# MAGIC Team rule: each developer clones their own Git folder and works on their own branch. Only one user runs Git operations per folder: switching the branch of a shared folder switches it for everyone. Use **Share** > **Copy link to create Git folder** to help a teammate clone their own.
# MAGIC
# MAGIC Production: the docs recommend workspace paths in Git folders only for development and testing. For staging and production Lakeflow Jobs, configure tasks to use the **Git provider** as the source (branch, tag or commit); every task in a run uses the same commit. Databricks recommends Declarative Automation Bundles for CI/CD (Part 2).
# MAGIC
# MAGIC Limits: working branch 1 GB; files over 10 MB are not viewable in the UI; each Git operation up to 2 GB memory and 4 GB disk writes; HTTPS only (no SSH); no GPG commit signing; delete branches in your Git provider; `.gitignore` only affects untracked files.
# MAGIC
# MAGIC ## Practice exam-style question (original)
# MAGIC You edited `orders_silver` while on `main`. Branch protection blocks pushes to `main`. What should you do?
# MAGIC - A) Reset `main`, then **Commit & Push** again
# MAGIC - B) Create a branch, **Commit & Push** it, then open a pull request in the Git provider
# MAGIC - C) Rebase `main` onto itself, then push
# MAGIC - D) Export the notebook and email it
# MAGIC
# MAGIC Answer: **B.** Uncommitted changes carry over to the new branch if they don't conflict. A throws your edits away, C does not get past branch protection, D skips review and history.
# MAGIC
# MAGIC ## Practice challenge
# MAGIC 1. Which Git folder action equals `git reset --hard` plus `git push --force`?
# MAGIC 2. Where do you delete a branch?
# MAGIC 3. A production job runs `orders_silver`. Should its task use a Git folder path or a Git provider source?
# MAGIC
# MAGIC Solution: 1) Reset (it loses commits locally and on the remote branch). 2) In your Git provider. 3) A Git provider source with a branch, tag or commit.
# MAGIC
# MAGIC Opening question: Ana and Ben share one Git folder and Ben switches it to `feature-dedup`. Ana is now on **`feature-dedup`** (B): a Git folder has one current branch for everyone who uses it.
# MAGIC
# MAGIC Previous lesson: A19 ABAC policies. Next: A20 Part 2, Declarative Automation Bundles and the Databricks CLI.
# MAGIC
# MAGIC ## Cell 5: cleanup
# MAGIC Drops the practice table, and the schema only if cell 3 created it. Delete the Git folder from the workspace browser when you are done.

# COMMAND ----------

spark.sql(
  "DROP TABLE IF EXISTS workspace.a20_git.bronze_orders")
if made:
    spark.sql("DROP SCHEMA workspace.a20_git")
# The Git folder stays. Delete it from the
#   workspace browser when you are done
