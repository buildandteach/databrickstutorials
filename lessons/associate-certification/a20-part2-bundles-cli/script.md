# A20 Part 2 Declarative Automation Bundles and the Databricks CLI — narration script

Databricks Data Engineer Associate exam prep, Lesson A20 Part 2. Exam guide Aug 2026, Section 5 Implementing CI/CD (10%).

## 01 hook
Exam question. The default catalog is dev, and the prod target sets it to prod. You deploy to prod, and pass catalog equals Q A on the command line. Which catalog does the job use?

## 02 welcome
Welcome to Build and Teach. Today we'll learn Declarative Automation Bundles, which used to be called Databricks Asset Bundles, and the Databricks C L I. One codebase, deployed to dev and prod.

## 03 follow
To follow along, grab the notebook and the cheat sheet from the Build and Teach databricks tutorials repo on GitHub. The link is in the description.

## 04 objectives
This is lesson twenty, part two, in section five, Implementing C I slash C D. Three objectives today. Use bundle variables and overrides to promote one codebase across dev, test, and prod. Deploy bundles that package Lakeflow Jobs, pipelines, and other assets. And use the Databricks C L I to validate, deploy, and manage them. Free Edition flag. I haven't deployed this bundle live, to Free Edition or anywhere. Every output I show is expected from the docs.

## 05 recap
In lesson thirteen, we built a nightly orders job in the U I. In part one, our notebook went into a Git folder, with branches and pull requests. Today, the job itself becomes code, and the same code deploys to dev and prod. The Foundations videos are linked in the description.

## 06 names
The names first. Databricks Asset Bundles are now Declarative Automation Bundles. Jobs are Lakeflow Jobs, and Delta Live Tables are Lakeflow pipelines. Bundles need the new Databricks C L I, version zero point two one eight or above. The old C L I, zero point one eight and below, is legacy.

## 07 what
So what is a bundle? It's infrastructure as code for your Databricks project. Your notebooks and S Q L files sit next to yammel files that describe resources, like jobs, pipelines, and dashboards. Exactly one databricks dot yammel sits at the root. Targets say where it deploys, and the C L I deploys the whole project as one unit.

## 08 trap
Here's the likely exam trap. Bundle variables are deployment time values. They're filled in when you deploy. Passing a different variable when you run the job doesn't change anything. To change a value for one run, use job parameters, with bundle run, dash dash params. And the other trap, hard coding workspace or warehouse I Ds, instead of using variables per target.

## 09 scenario
Here's the work scenario. We package the nightly orders job from lesson thirteen as one bundle, with a dev target and a prod target. The notebook, the S Q L, and the job are the same. Only two values change, the catalog, and the S Q L warehouse.

## 10 layout
Step one, the project. Databricks dot yammel at the root holds the bundle name, the variables, and the targets. The resources folder holds the job definition. The source folder holds the notebook and the S Q L file. You can start from a template, with databricks bundle init.

## 11 yml
Step two, databricks dot yammel. The bundle name, an include that pulls in the job file, and a catalog variable that defaults to dev. The warehouse I D variable uses a lookup. You write the warehouse name, and the C L I finds its I D at deploy time. No hard coded I Ds. Then the targets. Dev uses development mode, and it's the default. Prod uses production mode, and must deploy from the main branch. And prod overrides both variables, a prod catalog, and the prod warehouse. In a real project, each target also sets its own workspace host.

## 12 job
Step three, the Lakeflow Job, in its own file. It runs at two in the morning, Chicago time. The silver task runs the notebook, and passes the catalog variable as a parameter. The gold task depends on silver, and runs the S Q L file on the warehouse from the variable, with the same catalog. Nothing here names dev or prod. The target decides.

## 13 override
So who wins when a value is set twice? The docs list the order. First, dash dash var on the command. Second, environment variables starting with bundle var. Third, the variable overrides J S O N file. Fourth, the variables inside the target. And last, the top level default. Settings inside a target also take precedence over the same top level settings.

## 14 modes
Targets can set a deployment mode. Development mode prefixes resource names with dev and your name, pauses schedules and triggers, and allows concurrent runs. So your dev copy never runs on a schedule by surprise. Production mode checks that you're on the target's Git branch, and blocks cluster overrides. The docs recommend running production as a service principal.

## 15 cli
Step four, install the C L I. On a Mac, use Homebrew. Check the version. It must be zero point two one eight or above. Then log in with databricks auth login, which uses oh auth and saves a profile. Step five, the lifecycle. Validate checks the configuration. Plan previews the changes, without making any. Deploy uploads the files and creates or updates the job. Run starts it, and summary shows what's deployed. Destroy deletes everything the bundle deployed, permanently. Leave out dash t, and the default target is used.

## 16 expected
Expected, from the docs. Validate prints the bundle name, the target, the workspace path, and validation okay. It warns about properties that aren't in the schema. Deploy to dev creates a job called dev, your name, orders nightly, with its schedule paused. The bundle tracks its resources by I D in a state file in the workspace, not by name.

## 17 cicd
Step six, promotion. A common shape, in GitHub Actions. When a pull request opens, run validate and plan against prod. When it merges into main, deploy to prod, as a service principal. The same files you tested in dev get promoted. Nobody edits the prod job by hand.

## 18 ui
You don't even need a local install. Put databricks dot yammel at the root of a Git folder, and Databricks recognizes it as a bundle. The deploy dialog lets you pick a target, deploy, and run. It needs workspace files and serverless compute. To deploy to a different workspace, the docs say, use the C L I in a C I slash C D workflow.

## 19 free
In Free Edition, expected from the docs, you can put the bundle in a Git folder, validate it, deploy the dev target, and run the job on serverless. Free Edition has one workspace and one small warehouse, so point both lookups at that warehouse, and use two schemas instead of two catalogs. A separate prod workspace, service principals, and C I deploys are paid workspace only.

## 20 nb
Now the notebook, which is the silver task. Cell one reads the catalog and schema parameters. The job passes the catalog from the bundle variable. Cell two creates the schema only if it's missing, and three fictional orders. Cell three shows the rows, three expected. Then, after bundle destroy, the cleanup drops only what cell two created.

## 21 paid
Paid workspace only. In a real setup, the prod target points at its own workspace host, runs as a service principal, and grants view access to your team. Credentials never go in the file.

## 22 checklist
Here's the practical takeaway, a six point checklist. One databricks dot yammel at the root. Variables for anything that changes per target, like the catalog and warehouse, with lookups instead of I Ds. Dev in development mode, as the default. Prod in production mode, on the main branch. Validate and plan on every pull request. And deploy prod from C I, as a service principal.

## 23 snippet
The reusable snippet is the smallest useful databricks dot yammel. A name, an include for your resources, one variable, and two targets. Add your job file, and you're ready to validate.

## 24 examq
One more exam style question. The dev target uses development mode, and the job has a daily schedule. You deploy to dev. What happens? A, it runs daily in dev. B, it's deployed with a dev prefix, and the schedule is paused. C, the deploy fails. Or D, the schedule is deleted.

## 25 examans
The answer is B. Development mode pauses all schedules and triggers, and prefixes names with dev and your user name. A would only happen if you set the pause status to unpaused on purpose. And the schedule isn't deleted, and the deploy doesn't fail.

## 26 challenge
Your practice challenge. Question one. Which bundle command shows the changes a deploy would make, without making them? Question two. You pass catalog equals Q A with dash dash var to bundle run. Does the job that's already deployed use Q A? Question three. How many databricks dot yammel files can a bundle have, and where? Pause the video, and write down your answers.

## 27 answer
Here's the explanation. Question one, bundle plan. Question two, no. Bundle variables are resolved at deploy time, so either redeploy, or use a job parameter with dash dash params. Question three, exactly one, at the root of the bundle.

## 28 answer_hook
Back to the opening question. The answer is C, Q A. A value passed with dash dash var on the command wins over everything else, including the target. B is the trap. In real C I, avoid one off command line values for prod, so every deploy matches the files.

## 29 trick
Here's the memory trick. Variables at deploy, parameters at run. And the lifecycle is validate, plan, deploy, run.

## 30 close
Let's recap. Declarative Automation Bundles are Databricks Asset Bundles, renamed. Variables and target overrides promote one codebase, and dash dash var wins. Dev mode prefixes and pauses. Prod mode checks the branch. And the C L I validates, plans, deploys, and runs. Next time, in lesson twenty one, troubleshooting and optimization. The bundle, notebook, and cheat sheet are in the Build and Teach databricks tutorials repo on GitHub, in the lesson A twenty part two folder. Thanks for watching Build and Teach.
