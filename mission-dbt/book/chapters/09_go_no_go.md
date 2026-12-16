# ✅ Chapter 9 · Go / No-Go — tests

::: story
You can *build* data. Now you have to *trust* it. At Ground Control, nothing goes on air
without a **go / no-go** check. dbt's version is beautifully simple: a test is a query,
and it fails if it returns any rows.
:::

## 🧪 A test is SQL that returns bad rows

No new language. No framework. If your query returns rows, something is wrong:

```sql
-- a test that fails if any event_id is NULL
SELECT event_id
FROM {{ ref('silver_events') }}
WHERE event_id IS NULL
```

Zero rows = **GO**. Any rows = **NO-GO**, and the rows are the evidence.

## 🧰 Four generic tests

dbt ships with reusable tests. You declare them in a YAML file next to your models —
we use `models/docs/schema.yml`:

```yaml
version: 2

models:
  - name: silver_events
    description: Clean, typed telemetry joined to subsystem metadata.
    columns:
      - name: event_id
        description: Unique telemetry event identifier.
        tests:
          - unique
          - not_null
      - name: subsystem_code
        description: Canonical subsystem code (foreign key to bronze_subsystems).
        tests:
          - not_null
          - relationships:
              to: ref('bronze_subsystems')
              field: subsystem_code
      - name: status_clean
        tests:
          - accepted_values:
              values: ['NOMINAL', 'WARNING', 'CRITICAL', 'UNKNOWN']
```

| Test | Fails when… |
|------|-------------|
| `unique` | two rows share the value |
| `not_null` | the value is NULL |
| `relationships` | a value has no match in another model |
| `accepted_values` | the value is outside an allowed list |

Run them:

```bash
dbt test
```

```text
PASS unique_silver_events_event_id
PASS not_null_silver_events_event_id
PASS relationships_silver_events_subsystem_code__subsystem_code__ref_bronze_subsystems_
PASS accepted_values_silver_events_status_clean__NOMINAL__WARNING__CRITICAL__UNKNOWN
Done. PASS=6 WARN=0 ERROR=0 SKIP=0 TOTAL=6
```

::: concept
These tests are the contract of the silver layer. They encode a promise: *one row per
event, every event has a known subsystem, every status is one of four values*. When a
future change breaks that promise, the pipeline refuses to ship it.
:::

## 🏗️ Build + test together

`dbt build` runs seeds, models, **and** tests in dependency order, and stops the moment
a test fails. That's the CI story from Chapter 11 in one command:

```bash
dbt build
```

## 💥 Break-it lab: prove a test is just SQL

Don't take my word for it. Plant a test that always fails, run it, and read the output:

```sql
-- tests/always_fails.sql
SELECT 'this should never be here' AS problem
```

```bash
dbt test --select always_fails
```

dbt reports `FAIL`, shows the offending row, and exits non-zero. Delete the file and
you're clean again. You have just created a singular test — a custom `.sql` test in the
`tests/` folder.

::: gotcha
A favourite real-world trap: `unique` on a column that *looks* unique but isn't.
`event_id` had 40 retransmissions in the raw downlink. We only pass `unique` because
silver de-duplicates first. Tests don't just find bad data — they document your
assumptions about what "good" means.
:::

## 🧠 Systems check

::: quiz
**1.** What does a test have to return to *fail*?  
**2.** Which generic test checks that a column's values all appear in another table?  
**3.** Why run tests in `dbt build` rather than separately and hoping?
:::

::: checkpoint
**1.** At least one row — the "bad" rows are the evidence. **2.** `relationships`.
**3.** `dbt build` refuses to advance past a failure, so bad data can't reach the gold
layer or a dashboard.
:::

The data is now trusted *and* tested. Next: make it findable, with docs and lineage.
