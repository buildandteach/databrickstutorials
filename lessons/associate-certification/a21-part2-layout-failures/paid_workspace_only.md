# Paid workspace only: classic compute failures

Not available in Databricks Free Edition (serverless only). Not run for this lesson. From the Databricks docs (fetched Dec 7, 2026).

## Cluster startup failures (compute event log, termination code)

| Code (AWS names) | Meaning | First thing to try |
|---|---|---|
| `INIT_SCRIPT_FAILURE` | A cluster-scoped init script couldn't be loaded, or exited with a non-zero status | Remove the init script and restart to isolate it, then read the init script logs |
| `GLOBAL_INIT_SCRIPT_FAILURE` | A global init script (set by a workspace admin) failed | An admin fixes it |
| `SPARK_STARTUP_FAILURE` | The Spark driver didn't start in time (typically 200 seconds) | Remove custom Spark configs and init scripts, or try a different instance type |
| `AWS_INSUFFICIENT_INSTANCE_CAPACITY_FAILURE` | No capacity for that instance type in that zone | Another instance type or zone, or flexible node types |
| `AWS_RESOURCE_QUOTA_EXCEEDED` | The launch would exceed the cloud account's quota | Free up resources or request a quota increase |

Azure and Google Cloud have their own equivalents. Instance pools, or several tasks sharing one job cluster, cut repeated startup time.

## Library conflicts (cluster libraries)

The cluster's **Libraries** page marks failed packages and has a **Diagnose error** button. Check the **System Environment** section of the runtime's release notes before installing a different version of a preinstalled library. Pin versions.

## Out of memory: sizing

- Driver: a larger driver (after removing `collect()` / `toPandas()` on large data).
- Executor: to confirm memory is the cause, double the memory per core (for example 4 cores 16 GB to 4 cores 32 GB). If the job fails later or not at all, memory is the likely cause.
