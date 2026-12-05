# A20 Part 1 Git folders

Lesson A20 Part 1 of the **Databricks Data Engineer Associate exam prep series**: Databricks Git folders (formerly Repos). Clone, branch, switch, Commit & Push, and open a pull request in your Git provider, for **Databricks Free Edition** (unconfirmed, see below), with team-only steps in a separate file.

Exam relevance: *Databricks Certified Data Engineer Associate* exam guide (August 2026), **Section 5, Implementing CI/CD (10%)**:

- Manage your code development workflow within the Databricks workspace UI, including creating and switching between branches in Databricks Git folders (formerly Databricks Repos), committing and pushing changes, and creating pull requests.

Video coming soon.

Previous lesson: [A19 Attribute-based access control (ABAC) policies](../a19-abac-policies/). Next: A20 Part 2, Declarative Automation Bundles and the Databricks CLI.

## On the job

Your team's `orders-etl` repo has an `orders_silver` notebook. Task: drop orders with `amount <= 0`. Rule: nobody pushes straight to `main`.

1. Link GitHub: user icon > **Settings** > **Linked accounts** (the Databricks GitHub app is recommended; a token also works).
2. Clone: **Workspace** > your user folder > **Create** > **Git folder** (URL, provider, folder name). You need `CAN MANAGE` on the parent folder.
3. Branch: open the notebook, click the branch name next to its title, **Create Branch** `feature/orders-positive-amounts` based on `main`.
4. Edit, check the diff, write a commit message, **Commit & Push**.
5. Open the pull request **in GitHub** (base `main`, compare your branch), review, merge.
6. Back in Databricks: switch to `main` and **Pull** (pulling clears notebook state).

Memory trick: **Own folder, own branch, PR in the provider.**

## Where does each step happen?

| In Databricks (Git dialog) | In your Git provider |
|---|---|
| Create Branch, switch branches | Open the pull request |
| Commit & Push, Pull | Review and approve |
| Merge, rebase, reset, resolve conflicts | Merge into `main`, delete the branch |

## The traps

- **Shared folder, shared branch.** A Git folder has one current branch; switching a shared folder switches it for everyone. Each developer clones their own Git folder and works on their own branch.
- **Reset loses work.** Reset = `git reset --hard` plus `git push --force`: commits are lost locally AND on the remote branch. Merge is the safe default; rebase rewrites history and force-pushes.
- **Switching branches** carries uncommitted changes over (if no conflict) and removes assets that don't exist on the new branch; switching back recreates them with new IDs and URLs.
- **Production jobs:** the docs recommend Git folder workspace paths only for development; for staging and production Lakeflow Jobs, use the Git provider as the task source (branch, tag or commit).
- **Names:** Repos = Git folders (old `/Repos` paths still work). Databricks Asset Bundles = Declarative Automation Bundles (Part 2).

## Free Edition vs a paid workspace

| Free Edition (expected from the docs, UNCONFIRMED) | Paid workspace only |
|---|---|
| Link GitHub, clone your own repo, branch, Commit & Push, pull request on GitHub, run the notebook (cells 1 to 5). Git folders are not on the Free Edition unsupported-features list (checked Dec 5, 2026). You need a Git provider account. Free Edition restricts outbound internet access to trusted domains; reaching GitHub from Free Edition was **not** confirmed live. The Git CLI for Git folders is a Public Preview. | Production Git folders created by an admin with a service principal's Git credential, Can Run sharing, and automation that pulls `main` after each merged pull request. See `paid_workspace_only.md`. |

## Sample data only

Four fictional orders. Cell 3 creates `workspace.a20_git` only if it does not exist and stops if `bronze_orders` already exists. Cell 5 drops only what cell 3 created. The Git folder itself is not deleted.

## Checklist: Git folder workflow

1. **Own folder:** clone under your user folder.
2. **Branch:** Create Branch, based on `main`.
3. **Commit & Push:** check the diff, clear message.
4. **Pull request:** in your Git provider.
5. **After merge:** switch to `main`, then Pull.
6. **Merge, not reset.** Production jobs use a Git provider source.

Same steps with the Git CLI (Public Preview, web terminal):

```bash
git switch -c feature/orders-positive-amounts
git add orders_silver.py
git commit -m "Drop orders with amount <= 0"
git push -u origin feature/orders-positive-amounts
# then open the pull request in GitHub
```

## Practice

1. Which Git folder action equals `git reset --hard` plus `git push --force`? **Reset.**
2. Where do you delete a branch? **In your Git provider.**
3. A production job runs `orders_silver`: Git folder path or Git provider source? **Git provider source (branch, tag or commit).**

Exam-style question: you edited `orders_silver` on `main` and branch protection blocks pushes. **Create a branch, Commit & Push it, open a pull request in the provider.**

Opening question: Ana and Ben share one Git folder and Ben switches it to `feature-dedup`. **Ana is on `feature-dedup`.**

## Files

| File | What it is |
|---|---|
| `git_folders_a20_part1.ipynb` | The lesson notebook (authoritative) |
| `git_folders_a20_part1.py` | Databricks source form of the same notebook |
| `paid_workspace_only.md` | Production Git folder for a team (service principal, Can Run, sync after merge). Not run |
| `cheatsheet.pdf` | Two-page cheat sheet |
| `cheatsheet-spec.json` | Cheat sheet content spec |
| `script.md` | Lesson narration script |

## Validation

Every notebook code cell compiles as Python and the `.py` and `.ipynb` hold identical code. The PDF has 2 pages. **Nothing was run on Databricks:** behavior and outputs are expected from the Databricks docs (Git folders, Git folders concepts, Create and manage Git folders, Configure Git integration, Connect your Git provider, Git folder limits, What happened to Repos, CI/CD with Git folders, Use Git with Lakeflow Jobs, Free Edition limitations; fetched Dec 5, 2026).

Independent study material. Not affiliated with or endorsed by Databricks. No exam guarantee.
