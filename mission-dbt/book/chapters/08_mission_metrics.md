# 🥇 Chapter 8 · Mission metrics (gold)

::: story
The Flight Director doesn't want 18,000 rows. She wants three numbers: which subsystem
is unhealthy, which measurements are noisy, and who's been watching the console. That's
the gold layer — the answers, pre-computed.
:::

## 🥇 Gold is where you choose `table`

Silver is a `view` because it should always be fresh. Gold is usually a `table` because
it should always be **fast**. A dashboard shouldn't recompute a `GROUP BY` over 18,000
events every time someone refreshes it.

```sql
{{ config(materialized='table') }}
```

That one line overrides the project default. The trade-off is explicit:

| | `view` (bright, fresh) | `table` (fast, stored) |
|---|---|---|
| Storage | none | stores the rows |
| Read speed | recomputed each query | instant |
| Freshness | always current | as of the last `dbt run` |

Gold pays the storage cost so the mission gets speed. Choosing correctly is the job.

## 🛰️ Three answers

**Which subsystem is unhappy?**

```sql
-- models/gold/gold_subsystem_health.sql
{{ config(materialized='table') }}
SELECT
    subsystem_code,
    subsystem_name,
    criticality,
    COUNT(*)                                                     AS event_count,
    SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)                  AS anomaly_count,
    ROUND(100.0 * SUM(CASE WHEN is_anomaly THEN 1 ELSE 0 END)
          / COUNT(*), 2)                                         AS anomaly_rate_pct,
    ROUND(AVG(reading), 3)                                       AS avg_reading
FROM {{ ref('silver_events') }}
GROUP BY 1, 2, 3
ORDER BY anomaly_count DESC
```

```text
subsystem_code  subsystem_name  criticality  event_count  anomaly_count  anomaly_rate_pct
PWR             Power           CRITICAL          2250          206          9.16
ENG             Propulsion      CRITICAL          2312          198          8.56
GNC             Guidance        HIGH              2187          190          8.69
...
```

**Which measurements are noisiest?** `gold_channel_activity` — the same pattern, grouped
by `channel` instead of subsystem.

**Who's watching the console?** `gold_operator_load` — events and anomalies per operator.

::: concept
Notice these models contain no `CAST`, no `CASE` for statuses, no alias joins. All the
cleaning already happened in silver. Gold is almost pure aggregation over a table it can
trust. That separation is the reason the layers exist — each one gets simpler because the
one before it did its job.
:::

## 📈 From table to picture

A gold table is just rows. To *see* the story, query it and chart it — the labs do this
with Plotly:

```python
import plotly.express as px
df = query("SELECT * FROM gold_subsystem_health ORDER BY anomaly_count DESC")
px.bar(df, x="subsystem_code", y="anomaly_count", color="criticality",
       title="Anomalies by subsystem")
```

```mermaid
flowchart LR
  S["silver_events<br/>(view)"] --> G1["gold_subsystem_health<br/>(table)"]
  S --> G2["gold_channel_activity<br/>(table)"]
  S --> G3["gold_operator_load<br/>(table)"]
  G1 --> D["📊 Decisions"]
  G2 --> D
  G3 --> D
  style S fill:#f1f5f9,stroke:#64748b
  style G1 fill:#fbf7dd,stroke:#b59a1e
  style G2 fill:#fbf7dd,stroke:#b59a1e
  style G3 fill:#fbf7dd,stroke:#b59a1e
  style D fill:#e4f4ec,stroke:#1f7a4d
```

::: try
Add a fourth gold model of your own: `gold_anomalies_by_hour.sql`. Use
`EXTRACT(hour FROM event_ts)` to see whether anomalies cluster at a particular time of
day. Grouping by something *you* chose is how the pipeline becomes a tool instead of an
exercise.
:::

::: gotcha
Gold holds a **snapshot** as of the last run. If the downlink updates and you forget to
`dbt run`, the dashboard is quietly stale. That's the price of speed — and it's why the
next chapter adds tests, so a stale *or wrong* number gets caught rather than trusted.
:::

## 🧠 Systems check

::: quiz
**1.** Why materialise gold as `table` instead of `view`?  
**2.** Where did the status cleaning happen — gold or silver?  
**3.** What's the cost of that choice?
:::

::: checkpoint
**1.** Read speed for dashboards; gold is queried far more often than it changes.
**2.** Silver — gold only aggregates. **3.** Freshness: the table reflects the last
`dbt run`, not the live downlink.
:::

The numbers look right. But "looks right" has ended missions. Time to make the pipeline
*prove* it.
