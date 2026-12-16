# 🧹 Chapter 7 · Cleaning the signal (silver)

::: story
Bronze faithfully preserves the chaos. Now meet the chaos face to face. Here's what the
downlink actually contains:

- the same subsystem spelled `ENG`, `eng`, `Engine`, `Prop`, `E-01`;
- statuses like `ok`, `NOM`, `green`, `NOMINAL` — all meaning the same thing, plus a few
  events with no status at all;
- units of `C`, `degC`, `volts`, `V`, `pct`, `%`;
- 2% of readings missing entirely;
- 40 duplicated event ids (retransmissions from a noisy antenna);
- a sprinkle of events from a subsystem that doesn't exist (`X9`, `sensor-7`).
:::

The **silver layer's** entire job is to turn that into one clean, trustworthy table:
`silver_events`. This chapter is the heart of the material.

## 📋 The plan

```mermaid
flowchart LR
  B["bronze_telemetry"] --> C["silver_telemetry_clean<br/>(ephemeral)"]
  AL["seed: subsystem_aliases"] --> C
  ST["seed: status_map"] --> C
  UN["seed: unit_map"] --> C
  SP["seed: channel_specs"] --> C
  C --> E["silver_events<br/>(view)"]
  BS["bronze_subsystems"] --> E
  style C fill:#f1f5f9,stroke:#64748b
  style E fill:#e9ecfb,stroke:#3b4cca
```

Two models: an **ephemeral** intermediate that does the heavy lifting, and a stored
**view** that's the mission's single source of truth.

## 🧼 The intermediate: `silver_telemetry_clean`

```sql
{{ config(materialized='ephemeral') }}

WITH normalised AS (
    SELECT
        t.event_id,
        CAST(t.event_ts AS TIMESTAMP)             AS event_ts,
        a.subsystem_code,
        t.channel,
        CAST(t.reading AS DOUBLE)                 AS reading,
        COALESCE(u.unit_canonical, t.unit)        AS unit,
        COALESCE(s.status_clean, 'UNKNOWN')       AS status_clean,
        s.severity                                AS severity_code,
        t.operator,
        t.station,
        t.note,
        spec.nominal_min,
        spec.nominal_max,
        CASE
            WHEN t.reading IS NULL THEN NULL
            WHEN CAST(t.reading AS DOUBLE) < spec.nominal_min
              OR CAST(t.reading AS DOUBLE) > spec.nominal_max THEN TRUE
            ELSE FALSE
        END                                       AS is_out_of_range,
        ROW_NUMBER() OVER (
            PARTITION BY t.event_id
            ORDER BY CAST(t.event_ts AS TIMESTAMP) DESC
        )                                         AS _rn
    FROM {{ ref('bronze_telemetry') }} AS t
    JOIN {{ ref('subsystem_aliases') }} AS a
        ON t.subsystem_raw = a.alias
    LEFT JOIN {{ ref('status_map') }} AS s
        ON t.status_raw = s.status_raw
    LEFT JOIN {{ ref('unit_map') }} AS u
        ON t.unit = u.unit_raw
    LEFT JOIN {{ ref('channel_specs') }} AS spec
        ON a.subsystem_code = spec.subsystem_code
       AND t.channel = spec.channel
)

SELECT * EXCLUDE (_rn)
FROM normalised
WHERE _rn = 1
```

That's dense, so let's take it apart.

### 🌱 Normalising with seeds

Each `JOIN` to a seed is a translation table:

- `subsystem_aliases` collapses `Prop`, `eng`, `E-01` → `ENG`.
- `status_map` maps `ok`/`green` → `NOMINAL`, `crit`/`fault` → `CRITICAL`, and so on.
- `unit_map` turns `C`, `volts`, `pct`, `kbit/s` into `degC`, `V`, `%`, `kbps`.

This is exactly why we made those seeds. The messy knowledge lives in a reviewable CSV,
not buried in a giant `CASE` statement.

### ⚖️ `LEFT` vs `INNER` — a real decision

Look carefully at the join types, because each one is a deliberate choice:

| Join | Type | Consequence |
|------|------|-------------|
| `subsystem_aliases` | **INNER** | Unknown subsystems (`X9`, `sensor-7`) are **dropped** |
| `status_map` | LEFT + `COALESCE` | Missing statuses become `'UNKNOWN'`, not lost |
| `unit_map` | LEFT + `COALESCE` | Unmapped units keep their raw value |
| `channel_specs` | LEFT | No spec → no range check |

::: gotcha
An `INNER JOIN` to a lookup **silently deletes rows** when the lookup doesn't match. That
is *sometimes* the right business rule — "we only process telemetry from subsystems we
recognise" — but you must make that choice **on purpose**, and know how many rows it
costs you. Count before and after. (Ours drops ~0.4%, the `X9` events.)
:::

### 🚨 Detecting anomalies

The anomaly rule is the whole point of the pipeline:

```sql
CASE
    WHEN reading < nominal_min OR reading > nominal_max THEN TRUE
    ELSE FALSE
END AS is_out_of_range
```

Join that to the `status_map` severity and you get one honest flag:

```sql
(COALESCE(is_out_of_range, FALSE) OR COALESCE(severity_code, 0) >= 1) AS is_anomaly
```

Either the reading was outside its safe range, **or** the status wasn't nominal.

### 🧬 De-duplicating

`ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY event_ts DESC)` numbers each event's
retransmissions, newest first. Keeping `_rn = 1` keeps exactly one row per event id, so
downstream `unique` tests pass.

::: concept
An **ephemeral** model is logic, not storage. dbt inlines `silver_telemetry_clean` as a
CTE inside whatever `ref()`s it — so the warehouse never gets cluttered with an
intermediate table. Perfect for "just a step along the way".
:::

## 🥈 The trusted model: `silver_events`

```sql
SELECT
    e.event_id,
    e.event_ts,
    e.subsystem_code,
    r.subsystem_name,
    r.criticality,
    e.channel,
    e.reading,
    e.unit,
    e.status_clean,
    e.severity_code,
    e.is_out_of_range,
    (COALESCE(e.is_out_of_range, FALSE) OR COALESCE(e.severity_code, 0) >= 1) AS is_anomaly,
    e.operator,
    e.station,
    e.note
FROM {{ ref('silver_telemetry_clean') }} AS e
LEFT JOIN {{ ref('bronze_subsystems') }} AS r
    ON e.subsystem_code = r.subsystem_code
```

`silver_events` is the table the rest of the mission builds on. One row per real
event, clean types, canonical names, and a single `is_anomaly` flag.

::: try
Build it, then look at the cleanup in action:

```sql
SELECT status_clean, COUNT(*) FROM silver_events GROUP BY 1 ORDER BY 2 DESC;
```

You should see four clean values — `NOMINAL`, `WARNING`, `CRITICAL`, `UNKNOWN` — where
the raw table had a dozen spellings.
:::

## 🧠 Systems check

::: quiz
**1.** Why is `silver_telemetry_clean` ephemeral instead of a view?  
**2.** What does the `INNER JOIN` to `subsystem_aliases` cost us, and why might that be
acceptable?  
**3.** Why `COALESCE(s.status_clean, 'UNKNOWN')` instead of a plain inner join?
:::

::: checkpoint
**1.** It's an intermediate — no need to store it; dbt inlines it where needed.
**2.** Unknown-subsystem events are dropped; acceptable because we've decided we only
process recognised subsystems (and it's a tiny fraction). **3.** So missing statuses are
kept and flagged as `UNKNOWN` rather than silently deleted.
:::

Clean, typed, joined. Next: make it *useful*.
