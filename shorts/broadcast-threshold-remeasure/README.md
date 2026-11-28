# Broadcast Join Threshold: Restore It, Then Re-measure (Spark Tuning Basics)

Video: Short coming soon (pending review) on [youtube.com/@buildandteach](https://youtube.com/@buildandteach)

Companion to [Lesson A12, Spark Tuning Basics](../../lessons/associate-certification/a12-spark-tuning-basics/) in the Databricks Data Engineer Associate Series. Exam guide Section 3, Data Transformation and Modeling.

`spark.sql.autoBroadcastJoinThreshold` is the largest table size, in bytes, that Spark copies to every worker in a join instead of shuffling both sides. The Apache Spark default is `10485760` (10 MB). A value of `-1` turns automatic broadcast joins off.

A12 exam-style question: 5,000,000 orders join a small customers table, the plan shows `SortMergeJoin` with both sides shuffled, and the threshold is `-1`. What should you change? Answer: set the threshold back above the small table's size, then run the same query again and compare.

```python
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
print("baseline", time_it(orders_by_state))    # SortMergeJoin

spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "10485760")
print("broadcast", time_it(orders_by_state))   # BroadcastHashJoin

# serverless: hint the small side instead
orders.join(F.broadcast(customers), "customer_id")
```

| Run (local Apache Spark 4.0.1, not Databricks, median of 5) | Join | Time |
|---|---|---|
| Threshold `-1` | `SortMergeJoin` | 1.46 s |
| Threshold `10485760` (10 MB) | `BroadcastHashJoin` | 0.67 s |

Same 4 rows, about 2x faster. Change one setting at a time. The other trap: more executors do not fix skew. One huge partition is still one task. Adaptive Query Execution (AQE) skew join handling splits a skewed partition into smaller tasks.

Free Edition (serverless): you can set `spark.sql.shuffle.partitions` and use a broadcast hint. The threshold, `spark.default.parallelism` and executor or driver memory are classic compute (paid) settings. `time_it` and `orders_by_state` are defined in the A12 lesson.

## Memory trick

One knob at a time. Then measure again.

One-page reference: [cheatsheet.pdf](cheatsheet.pdf)
