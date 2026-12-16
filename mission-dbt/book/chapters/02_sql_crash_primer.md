# 🧮 Chapter 2 · SQL, the console language

::: story
Every console at Ground Control is really just a place to type SQL and read the
answer. Before we build pipelines, let's make sure you can talk to the database. This
chapter is a rapid, mission-essential briefing — not a complete SQL primer.
:::

If you already write SQL comfortably, skim this and move on. If not, this is the
minimum you need for everything that follows. We'll query the mission's two raw tables:

| Table | One row is… | Size |
|-------|-------------|------|
| `telemetry_raw` | a single reading beamed down from ARGO-7 | ~18,000 |
| `subsystem_reference` | the description of one spacecraft subsystem | 8 |

## 🔍 SELECT, WHERE, ORDER BY

The three things you'll type a thousand times.

```sql
SELECT event_id, subsystem_raw, channel, reading
FROM telemetry_raw
WHERE channel = 'thrust'
ORDER BY reading DESC
LIMIT 10;
```

- `SELECT` picks columns. `*` means "all of them".
- `WHERE` filters rows.
- `ORDER BY` sorts; `DESC` is largest-first.
- `LIMIT` caps the output — your best friend on a big table.

## 🏷️ Naming things (aliases and CAST)

Give columns clearer names with `AS`, and convert types with `CAST`.

```sql
SELECT
    event_id,
    CAST(reading AS DOUBLE) AS reading_value,
    CAST(event_ts AS TIMESTAMP) AS recorded_at
FROM telemetry_raw;
```

::: concept
`telemetry_raw.reading` arrives as text because raw CSVs are just text. Until you
`CAST` it, `'9' > '10'` is true (string comparison!). Casting is the difference between
a number and a number-shaped string — a classic way to make wrong dashboards.
:::

## 📊 Summarising with GROUP BY

`GROUP BY` collapses many rows into one per group, using aggregate functions.

```sql
SELECT
    channel,
    COUNT(*)          AS events,
    ROUND(AVG(reading), 2) AS avg_reading
FROM telemetry_raw
GROUP BY channel
ORDER BY events DESC;
```

Common aggregates: `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`.

## 🔗 Joining two tables

A **JOIN** stitches tables together on a shared key. Telemetry identifies subsystems by
a messy alias; `subsystem_reference` holds the canonical list. A join connects them.

```mermaid
flowchart LR
  T["telemetry_raw<br/>subsystem_raw = 'Prop'"] -- "= alias" --> D{"JOIN"}
  A["subsystem_aliases<br/>alias='Prop' → subsystem_code='ENG'"] --> D
  D --> R["subsystem_reference<br/>ENG → Propulsion"]
```

```sql
SELECT
    t.event_id,
    r.subsystem_name,
    t.channel,
    t.reading
FROM telemetry_raw   AS t
JOIN subsystem_reference AS r
    ON t.subsystem_raw = r.subsystem_code;
```

- **INNER JOIN** (just `JOIN`) keeps only rows that match on both sides.
- **LEFT JOIN** keeps every row from the left table, filling `NULL` where there's no
  match — essential when you want to *find* the unmatched rows.

::: gotcha
"Where did my rows go?" is almost always a join that matched less than you expected.
Always compare `COUNT(*)` before and after a join.
:::

## 🌿 CASE WHEN — branching logic

```sql
SELECT
    event_id,
    reading,
    CASE
        WHEN reading > 60 THEN 'HIGH'
        WHEN reading < 40 THEN 'LOW'
        ELSE 'NOMINAL'
    END AS band
FROM telemetry_raw;
```

## 🧩 CTEs — name your steps

A **Common Table Expression** (`WITH … AS (…)`) lets you break a query into named
steps. It's the single biggest readability win in SQL.

```sql
WITH anomalies AS (
    SELECT * FROM telemetry_raw WHERE status_raw IN ('WARN', 'FAULT', 'CRIT')
)
SELECT channel, COUNT(*) AS anomaly_events
FROM anomalies
GROUP BY channel
ORDER BY anomaly_events DESC;
```

::: note
Every dbt model you write is built from exactly these pieces. That's the whole trick —
dbt just wraps your SQL in the right `CREATE … AS` for you.
:::

## 🧠 Systems check

::: quiz
**1.** What does `LEFT JOIN` keep that `INNER JOIN` doesn't?  
**2.** Why does `CAST(reading AS DOUBLE)` matter before you do maths?  
**3.** Rewrite this with a CTE: "count events per subsystem for the `PWR` subsystem".
:::

::: checkpoint
**1.** All rows from the left table, even when nothing matches on the right (NULLs fill
in). **2.** So comparisons and averages are numeric, not alphabetical. **3.** Wrap a
`SELECT … WHERE subsystem_raw = 'PWR'` in `WITH pwr AS (…)` and aggregate over it.
:::

You now speak enough SQL. Time to meet the thing that makes it *engineering*.
