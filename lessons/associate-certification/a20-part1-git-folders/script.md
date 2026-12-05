# A20 Part 1 Git folders — narration script

Databricks Data Engineer Associate exam prep, Lesson A20 Part 1. Exam guide Aug 2026, Section 5 Implementing CI/CD (10%).

## 01 hook
Exam question. Ana and Ben share one Git folder. Ben switches it to a feature branch. A minute later, Ana opens a notebook in that folder. Which branch is she on?

## 02 welcome
Welcome to Build and Teach. Today we'll learn Git folders, which used to be called Repos. You'll create a branch, commit and push, and open a pull request, the way the exam expects.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson twenty, part one, of our Databricks Data Engineer Associate series, in section five, Implementing C I slash C D, ten percent of the exam. The objective says, manage your code workflow in the workspace, including creating and switching branches in Git folders, committing and pushing changes, and creating pull requests. Free Edition flag. Git folders aren't on the Free Edition unsupported list, but you need a Git provider account, like a free GitHub account. I haven't run these steps live, so every result I show is expected from the docs.

## 05 recap
In lessons thirteen to fifteen, Lakeflow Jobs ran our notebooks. Today, the code those jobs run goes under version control. In part two, we package and deploy it with Declarative Automation Bundles and the Databricks C L I. The Foundations videos are linked in the description.

## 06 names
First, the names. Repos are now called Git folders. The core features didn't change, only the terms. A repo could only live under the Repos folder. A Git folder can live at any level of your workspace, and your old Repos paths still work. And Databricks Asset Bundles are now Declarative Automation Bundles. The exam uses the new names, so learn both.

## 07 what
So what is a Git folder? It's a visual Git client inside your workspace. It clones a remote repository into a folder, and from there you create and switch branches, commit and push, pull, and compare diffs. You can also merge, rebase, reset, and resolve conflicts. It connects over H T T P S only, not S S H, and most Git operations need the can manage permission.

## 08 trap
Here's the likely exam trap. Where does each step happen? In Databricks, you create and switch branches, commit and push, pull, and merge, rebase, or reset. The pull request is opened and reviewed in your Git provider, like GitHub. Deleting a branch happens there too. The docs say it plainly. Can't push to main? Create a branch, and open the pull request in your provider.

## 09 setup
Step one, connect your Git provider. Open Settings, then Linked accounts, and add a Git credential. For GitHub, the docs recommend linking the Databricks GitHub app, or you can paste a personal access token. You can clone a public repo without credentials, but pushing needs credentials with write access. Step two, clone. In your user folder, choose Create, then Git folder. Paste the repository U R L, pick the provider, and name the folder. Sparse checkout is only for very large repos. Then click Create Git folder.

## 10 scenario
Here's the work scenario. Your team's orders E T L repo has an orders silver notebook. Your task is to drop orders with an amount of zero or less. The rule is, nobody pushes straight to main. So you'll branch, edit, commit and push, then open a pull request, get a review, and merge.

## 11 branch
Step three, create a branch. Open the notebook, and click the branch name next to its title. That opens the Git dialog. Click Create Branch, name it feature slash orders positive amounts, base it on main, and click Create. Step four, switching branches, uses the same dropdown. Uncommitted changes carry over if they don't conflict. And a notebook that doesn't exist on the new branch is removed. Switch back, and it's recreated with a new I D and U R L. So commit or discard first.

## 12 commit
Step five. Edit the notebook on the feature branch. Here we add a filter for amounts above zero. Open the Git dialog. The changed files are highlighted, with a diff. Type a commit message, which is required, and click Commit and Push. One button commits and pushes the branch. Step six, the pull request. In GitHub, open a new pull request, from your feature branch into main. A teammate reviews and approves it, and you merge it. Back in Databricks, switch to main and click Pull. Pulling clears the notebook's state, like cell outputs.

## 13 kebab
The menu next to the branch has three more actions. Merge runs git merge. It keeps the history and needs no force push, so the docs recommend it for beginners. Rebase rewrites history and then force pushes. Reset equals git reset hard, plus a force push. It throws away your commits, both locally and on the remote branch. If a merge conflicts, resolve it in the U I, mark it as resolved, or abort.

## 14 team
Now the team rule from the docs. Each developer clones their own Git folder, and works on their own branch. Only one user should run Git operations in a folder. If several people share one folder and someone switches the branch, it switches for everyone. To help a teammate, use Share, then Copy link to create Git folder. They get their own clone.

## 15 prod
What about production? The docs say, use workspace paths in a Git folder only for development and testing. For staging and production Lakeflow Jobs, point the tasks at your Git provider, with a branch, tag, or commit. Every task in a run uses the same commit. Another option is a production Git folder, created by an admin and updated by automation. For full C I slash C D, Databricks recommends bundles. That's part two.

## 16 limits
A few limits from the docs. A working branch is limited to one gigabyte. You can't view files over ten megabytes in the U I. Each Git operation gets up to two gigabytes of memory, and four gigabytes of disk writes. You delete branches in your Git provider. And git ignore only affects files that were never committed.

## 17 free
In Free Edition, expected from the docs, you can link GitHub, clone your own repo, branch, commit and push, open the pull request on GitHub, and run the notebook. Two things I couldn't confirm. Free Edition limits outbound internet to trusted domains, and the Git C L I is in Public Preview. Production Git folders with service principals are team features, so I show them as concepts.

## 18 nb_where
Now the notebook. Run it from inside your Git folder. Cell one uses the Databricks S D K to read the notebook's path. Cell two walks up that path until it finds the Git folder, then prints the repo U R L, the current branch, and the commit. Run it on main, then on your feature branch, and the branch changes. Outside a Git folder, it says so.

## 19 nb_data
Cell three creates a practice schema only if it's missing, with four fictional orders, including a duplicate, a zero, and a negative amount. Cell four is the change you commit. On the feature branch, filter amounts above zero, and drop duplicate order I Ds. Expected, only order one oh one remains. Cell five cleans up, and drops only what cell three created.

## 20 paid
Paid workspace, team setup. An admin creates a production Git folder outside user folders, using a service principal's credential, and gives most people can run access. After each merged pull request, automation pulls main with the Repos A P I, like this.

## 21 checklist
Here's the practical takeaway, a six step checklist. One, clone your own Git folder. Two, create a branch based on main. Three, check the diff, write a clear message, and commit and push. Four, open the pull request in your Git provider. Five, after the merge, switch to main and pull. Six, prefer merge over reset, and point production jobs at the Git provider.

## 22 snippet
The reusable snippet is the same workflow as Git commands. With the Git C L I preview, from the web terminal, switch to a new branch, add the file, commit, and push. Then open the pull request in GitHub.

## 23 examq
One more exam style question. You edited the orders silver notebook while on main, and branch protection blocks pushes to main. What do you do? A, reset main and push again. B, create a branch, commit and push it, then open a pull request in the Git provider. C, rebase main onto itself. Or D, export the notebook.

## 24 examans
The answer is B. Create a branch, and your uncommitted edits carry over. Commit and push the branch, then open the pull request in your provider. That's exactly what the docs say. A, reset, throws away your edits. C doesn't get past branch protection. And D skips review and history.

## 25 challenge
Your practice challenge. Question one. In a Git folder, which action is the same as a hard reset, plus a force push? Question two. Where do you delete a branch? Question three. A production job runs the orders silver notebook. Should its task use a path in a Git folder, or a source in your Git provider? Pause the video, and write down your answers.

## 26 answer
Here's the explanation. Question one, reset. It loses your commits, both locally and on the remote branch. Question two, in your Git provider, not in Databricks. Question three, a Git provider source, with a branch, tag, or commit, so every task in the run uses the same code. Git folder paths are for development.

## 27 answer_hook
Back to the opening question. The answer is B, the feature branch. A Git folder has one current branch, so when Ben switched it, he switched it for Ana too. A is the trap. The fix is for each developer to clone their own Git folder, and work on their own branch.

## 28 trick
Here's the memory trick. Own folder, own branch, pull request in the provider.

## 29 close
Let's recap. Git folders are Repos, renamed. You branch, switch, and commit and push in Databricks. Pull requests happen in your Git provider. Merge is the safe default, and reset loses commits. Next time, in part two, we package this job with Declarative Automation Bundles, and deploy it with the Databricks C L I. The notebook and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A twenty part one folder. Thanks for watching Build and Teach.
