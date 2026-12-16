# 🥉 Chapter 6 · Stage one — raw capture (bronze)

::: story
The downlink is live and the raw tables are declared. Time to build the first layer of
the pipeline. In mission-speak, this is where we **book the telemetry into the log** —
faithfully, warts and all.
:::

## 🪜 The three stages, precisely

Every pipeline in this material moves through three stages. Each has one job:

```mermaid
flowchart LR
  R["🛰️ Raw<br/>exactly as received"] --> B["🥉 Bronze<br/>faithful copy"]
  B --> S["🥈 Silver<br/>clean + joined"]
  S --> G["🥇 Gold<br/>metrics"]
  style B fill:#fbf3e8,stroke:#b07d3a
  style S fill:#f1f5f9,stroke:#64748b
  style G fill:#fbf7dd,stroke:#b59a1e
```

| Stage | Its one job | Materialization |
|-------|-------------|-----------------|
| 🥉 **Bronze** | A faithful copy of the source, at most light renaming | `view` |
| 🥈 **Silver** | Clean, type, normalise, join — one trusted table | `view` / `ephemeral` |
| 🥇 **Gold** | Answer business questions, fast | `table` |

Bronze is deliberately boring. Its superpower is *doing nothing*: because it's a view,
it never goes stale, and it stays directly traceable to the downlink.

## 🥉 Building bronze

Two models, one per raw table. First the telemetry:

```sql
-- models/bronze/bronze_telemetry.sql
SELECT
    event_id,
    event_ts,
    subsystem_raw,
    channel,
    reading,
    unit,
    status_raw,
    operator,
    station,
    note
FROM {{ source('downlink', 'telemetry_raw') }}
```

…and the subsystem lookup:

```sql
-- models/bronze/bronze_subsystems.sql
SELECT
    subsystem_code,
    subsystem_name,
    criticality
FROM {{ source('downlink', 'subsystem_reference') }}
```

Build them:

```bash
dbt run
```

Both come out as **views**, because the project default is `view`. Nothing was
copied — DuckDB stores the query, not the rows.

::: concept
Notice you never wrote `CREATE VIEW`. dbt read
`models/ground_control+materialized: view` from `dbt_project.yml` and generated the DDL.
Materialization is a *choice*, and the default is a good one for raw layers: always
fresh, zero storage.
:::

## ✅ Did it work?

Ask the warehouse directly:

```sql
SELECT
    (SELECT COUNT(*) FROM bronze_telemetry)   AS telemetry_rows,
    (SELECT COUNT(*) FROM bronze_subsystems)  AS subsystem_rows;
```

```text
telemetry_rows  subsystem_rows
     18000            8
```

::: note
Bronze holds all 18,000 raw events — including the messy ones. We *want* the mess here.
Cleaning is the next stage's job, and keeping raw data untouched means we can always
re-derive the clean version if our rules change.
:::

::: try
Run `dbt run --select bronze_telemetry` and watch the log. Because `bronze_telemetry`
depends on a source (not another model), dbt treats the source as an input and builds
just this one node. Selective runs are how you work quickly on a big project.
:::

::: gotcha
If `dbt run` says `Catalog Error: Table … does not exist`, the raw layer isn't loaded.
Run `.venv/bin/python mission-dbt/data/load_raw.py` first. Sources point at tables that must
already be in the warehouse — dbt doesn't create them.
:::

## 🧠 Systems check

::: quiz
**1.** Why is a `view` a good default for the bronze layer?  
**2.** Bronze renames almost nothing. Why keep the raw column `subsystem_raw` rather than
cleaning it here?  
**3.** What does bronze protect downstream when your cleaning rules change?
:::

::: checkpoint
**1.** It stores the query, so it's cheap and always reflects the latest raw data.
**2.** Bronze's job is faithful capture; cleaning belongs to silver, so the layer stays
traceable to the source. **3.** The original values — you can always re-derive silver
differently without losing anything.
:::

Raw captured. Now the hard, satisfying part: turning noise into signal.
