# 🌌 Chapter 12 · Deep space

::: story
You've built a real pipeline: raw capture, cleaning, metrics, tests, docs, and a
production run. That's the 90% of dbt that 90% of teams use. This last chapter is the
map of what's over the horizon — so you know the names and when to reach for them.
:::

## 🧬 Macros — write your own Jinja

A **macro** is a reusable function, written in Jinja, that expands into SQL.

```sql
{% macro celsius_to_fahrenheit(celsius_col) %}
    ({{ celsius_col }} * 9.0 / 5.0 + 32.0)
{% endmacro %}
```

```sql
SELECT
    channel,
    {{ celsius_to_fahrenheit('reading') }} AS reading_f
FROM {{ ref('silver_events') }}
WHERE unit = 'degC'
```

::: concept
Macros let you express a rule once and reuse it everywhere — the same reason we used
seeds for the messy mappings. Use them when you repeat the *same logic* in three or more
models. Until then, plain SQL is easier to read. **Don't over-abstract early.**
:::

## 📸 Snapshots — remember how data used to look

A `table` is overwritten on every run; a **snapshot** keeps the history. Snapshot a table
and dbt records slowly-changing dimensions for you: what a value was, and when it
changed.

```bash
dbt snapshot
```

Reach for snapshots when someone asks "what did this look like last month?" and the
source only stores *now*.

## ➕ Incremental models — process only what's new

Our gold tables are small, so we rebuild them. But telemetry grows without limit. An
**incremental** model appends only new rows since the last run:

```sql
{{ config(materialized='incremental') }}

SELECT * FROM {{ ref('silver_events') }}
{% if is_incremental() %}
WHERE event_ts > (SELECT MAX(event_ts) FROM {{ this }})
{% endif %}
```

This is the materialization for huge, append-only data. It's more moving parts — filters
must be correct — so you adopt it when volume demands it, not before.

## 📦 Packages — stand on shoulders

dbt packages are installable sets of macros and tests. Add one in `packages.yml` and run
`dbt deps`:

```yaml
packages:
  - package: dbt-labs/dbt_utils
    version: [">=1.0.0"]
```

`dbt_utils` gives you dozens of tested helpers, from `surrogate_key` to a more powerful
`unique_combination_of_columns` test.

## 📤 Exposures — the last mile

An **exposure** declares what consumes your data downstream — a dashboard, a notebook, a
model that another team owns. It extends the lineage graph past your project so you can
answer "what breaks if this column changes?" all the way to the Flight Director's screen.

## 🌟 The habits that matter more than features

::: checkpoint
The tools above are optional. These habits are not:

- **One model, one job.** If a model is doing two things, it's two models.
- **`ref()` and `source()` always.** Never hard-code a table name.
- **Test your keys.** `unique` + `not_null` on every primary key, `relationships` across
  joins.
- **Choose materializations deliberately.** `view` for fresh, `table` for fast,
  `ephemeral` for steps, `incremental` for volume.
- **Document as you go.** The `schema.yml` you skip today is the archaeology someone does
  next quarter.
- **Version-control everything**, and let CI run `dbt build` on every change.
:::

## ➡️ Where to go next

- **dbt docs:** the official documentation and the "dbt Fundamentals" learning path.
- **The `dbt_utils` package:** read its macro list — it's a catalogue of problems you'll
  hit.
- **Your own capstone:** model a question nobody gave you. "Anomalies by hour of day."
  "Which operator handles the most critical-subsystem events?" Build it, test it,
  document it. That's the whole job.

::: note
You came in not knowing what dbt was. You leave able to build a layered, tested,
documented, production-ready data pipeline — and to explain *why* every layer exists.
That is the real skill. The rest is syntax, and syntax is in the Cheat Sheet.
:::

Mission complete, Commander. 🚀
