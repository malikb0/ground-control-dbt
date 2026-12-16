# 🚑 Error catalogue

Every mission has its alarms. Here's how to read the common ones — what it means, and
what to do. Skim the table first; the details follow.

| Alarm says… | Most likely cause | Fix |
|-------------|-------------------|-----|
| `Compilation Error … depended on a node named 'x' which was not found` | a `ref()`/`source()` typo or missing model | fix the name; check the file exists |
| `Catalog Error: Table … does not exist` | raw layer not loaded, or model not built yet | load raw / run the upstream model |
| `Binder Error: … column … not found` | wrong column name or wrong layer | check the spelling and the source schema |
| `Database Error: Parser Error` | SQL syntax (often a trailing comma) | read the caret `^` in the message |
| `IO Error: Could not set lock on file` | DuckDB still open elsewhere | close/restart the kernel, retry |
| `FAIL unique_...` | duplicate keys | find the dupes, de-dupe or add a key |
| `FAIL not_null_...` | NULLs where you promised none | clean upstream or relax the test |
| `FAIL relationships_...` | orphan rows (no match on the other side) | inner-join them out or extend the lookup |
| `FAIL accepted_values_...` | an unexpected value shape | normalise it, or widen the allowed list |
| `No nodes found` | `--select` matched nothing | check the selector/spelling |
| `dbt: command not found` | wrong environment | use `../../.venv/bin/dbt` |

---

## 🔹 Compilation Error — `depended on a node named … which was not found`

```text
Compilation Error in model silver_events
  Model 'model.ground_control.silver_events' (models/silver/silver_events.sql)
  depends on a node named 'bronze_telemetri' which was not found
```

**Cause.** A `ref()` or `source()` points at something that doesn't exist — usually a
typo, or a model you haven't created yet.

**Fix.** Check the spelling. `dbt ls` lists every node dbt can see. Remember `ref()`
takes the **filename without `.sql`**.

## 🔹 Catalog Error — `Table … does not exist`

**Cause.** Two very different situations:

1. A `{{ source(...) }}` table isn't in the warehouse — the raw layer wasn't loaded.
2. `{{ ref(...) }}` compiled to a table that hasn't been built yet.

**Fix.** For raw data: `.venv/bin/python mission-dbt/data/load_raw.py`. For models:
`dbt run` (or run the upstream model first).

## 🔹 Binder Error — `column … not found`

```text
Binder Error: Could not find a column named "subsystem" in FROM clause
```

**Cause.** You asked for a column that doesn't exist in that table. Common when you're
one layer ahead of reality (e.g. using `subsystem_code` before silver has created it, or
the raw column is actually `subsystem_raw`).

**Fix.** Inspect the table: `SELECT * FROM bronze_telemetry LIMIT 1;` and use the real
column name.

## 🔹 Test failure — `unique` / `not_null`

```text
FAIL 3 unique_silver_events_event_id
```

**Cause.** The test ran a query and got rows — the dupes/NULLs themselves. dbt shows a
sample in `target/run/`.

**Fix.** Decide the business rule. Duplicate ids from retransmission? De-dupe with
`ROW_NUMBER()` (see Chapter 7). NULLs? Either clean upstream or remove the test if NULLs
are genuinely allowed — but *decide*, don't ignore.

## 🔹 Test failure — `relationships`

**Cause.** Some value in the child column has no match in the parent (an "orphan") —
e.g. an event whose `subsystem_code` isn't in `bronze_subsystems`.

**Fix.** Either drop orphans with an INNER JOIN (and accept the row loss), or add the
missing value to the lookup seed. Count the rows either way.

## 🔹 `IO Error: Could not set lock on file … .duckdb`

**Cause.** DuckDB allows one writer. Another connection (a notebook, a previous run, a
`dbt docs serve`) still holds the file.

**Fix.** Stop the other connection / restart the notebook kernel, then retry. Avoid
opening the same `.duckdb` read-write in two places at once.

## 🔹 `No nodes found` / selector matched nothing

**Cause.** `--select` had a typo or used the wrong graph direction.

**Fix.** `dbt ls --select your_selector` to see what matches. Remember `+model` is
upstream, `model+` is downstream.

## 🔹 Jinja errors — `'ref' is undefined` / `UndefinedError`

**Cause.** You used `{{ ref() }}` or `{{ source() }}` somewhere that isn't compiled by
dbt (a plain SQL file, or you're running raw SQL in the notebook), or you misspelled the
Jinja tag.

**Fix.** `ref()`/`source()` only work inside dbt models. In an ad-hoc query, use the real
table name.

## 🔹 Circular dependency

```text
Found a cycle: model.a -> model.b -> model.a
```

**Cause.** Two models `ref()` each other. Data can't flow in a circle.

**Fix.** Break the loop: extract the shared logic into a third model both depend on.

## 🔹 `dbt: command not found` / dbt can't find a project

**Cause.** Wrong environment or wrong directory.

**Fix.** Run from `mission-dbt/dbt_project` using the shared environment:

```bash
cd mission-dbt/dbt_project
../../.venv/bin/dbt build
```

## 🔹 Stale / partial parse surprises

`Unable to do partial parsing … Starting full parse` is **normal** and harmless — dbt is
rebuilding its cache. It is not an error. If results ever look impossible, `dbt clean`
then rebuild.
