# 📋 Cheat sheet

The one-page survival guide for the Ground Control console. Pin it next to you.

## ⌨️ Commands you'll actually type

| Command | What it does |
|---------|--------------|
| `dbt seed` | Load `seeds/*.csv` into the warehouse as tables |
| `dbt run` | Build every model |
| `dbt test` | Run every test |
| `dbt build` | seed + run + test, **in dependency order** |
| `dbt compile` | Render Jinja → SQL without running it |
| `dbt ls` | List nodes (models, seeds, sources, tests) |
| `dbt docs generate` | Build the docs site + catalog |
| `dbt docs serve` | Open the interactive lineage site |
| `dbt clean` | Delete `target/` and `dbt_packages/` |
| `dbt debug` | Check config + connection |

All of these run from `mission-dbt/dbt_project`, using the shared environment:
`../../.venv/bin/dbt <command>`.

## 🎯 Selecting a subset

| Syntax | Means |
|--------|-------|
| `--select my_model` | just this model |
| `--select +my_model` | this model **and everything upstream** (ancestors) |
| `--select my_model+` | this model and everything downstream (descendants) |
| `--select tag:nightly` | everything with that tag |
| `--exclude stg_*` | everything except matches |

## 📥 The three inputs

| Input | Declared as | Referenced with | Loaded by |
|-------|-------------|-----------------|-----------|
| Raw table | `source()` in `sources.yml` | `{{ source('downlink', 'telemetry_raw') }}` | your ingestion script |
| Seed | a CSV in `seeds/` | `{{ ref('subsystem_aliases') }}` | `dbt seed` |
| Model | a `.sql` in `models/` | `{{ ref('silver_events') }}` | `dbt run` |

## 🔹 Materializations

| Value | Stores | Use when |
|-------|--------|----------|
| `view` | the query, not rows | data must stay fresh (raw, cleaned) |
| `table` | the rows | data must be fast to read (metrics) |
| `ephemeral` | nothing — inlines as a CTE | intermediate step, never queried alone |
| `incremental` | rows, appending | huge, append-only sources |

```sql
{{ config(materialized='table') }}
```

Project-wide default:

```yaml
models:
  ground_control:
    +materialized: view
```

## 🧪 Tests at a glance

| Test | Fails when |
|------|-----------|
| `not_null` | a value is NULL |
| `unique` | a value appears twice |
| `accepted_values` | a value isn't in the allowed list |
| `relationships` | a value has no match in another model |

```yaml
columns:
  - name: event_id
    tests: [unique, not_null]
  - name: subsystem_code
    tests:
      - relationships:
          to: ref('bronze_subsystems')
          field: subsystem_code
```

A **singular test** is any `.sql` file in `tests/` that returns the bad rows.

## 🧬 Jinja you'll use

```sql
{{ ref('model_name') }}                 -- another model or seed
{{ source('source_name', 'table') }}    -- a declared raw table
{{ config(materialized='table') }}      -- per-model settings
{{ doc('block_name') }}                 -- a reusable description
{{ var('my_variable') }}                -- a project variable
```

## 🗂️ Minimum project layout

```text
mission-dbt/dbt_project/
├── dbt_project.yml     project config
├── profiles.yml        connections (dev / prod)
├── models/
│   ├── sources.yml     declared raw tables
│   ├── bronze/         raw layer
│   ├── silver/         cleaned layer
│   ├── gold/           metric layer
│   └── docs/schema.yml tests + descriptions
├── seeds/              small CSVs
├── tests/              singular tests
└── macros/             Jinja functions
```

## 🏆 The golden rules

1. **Never hard-code a table name** — use `ref()` or `source()`.
2. **One model, one job.**
3. **Test every primary key** (`unique` + `not_null`) and every join (`relationships`).
4. **Pick materializations deliberately**, not by habit.
5. **Run `dbt build`, not `dbt run`,** before you call it done.
