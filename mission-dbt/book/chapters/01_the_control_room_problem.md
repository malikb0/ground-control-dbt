# 🧩 Chapter 1 · The control-room problem

::: story
**MISSION LOG, DAY 1.** You ask for the anomaly report. Somebody points you at a
folder called `scripts_final_v3`. Inside are 41 SQL files, four of them named
`report_final`, one named `report_final_ACTUAL`, and a shell script that runs them "in
the right order" — except nobody remembers the right order.
:::

This is not a Strawman. It is how most data teams actually operate before they adopt a
tool like dbt. It works, until it doesn't.

## 🔥 What goes wrong without dbt

<table>
<thead><tr><th>The symptom</th><th>What it costs you</th></tr></thead>
<tbody>
<tr><td>SQL copy-pasted across dozens of scripts</td><td>Fix a bug in one place; it stays broken in seven others</td></tr>
<tr><td>Nobody knows what depends on what</td><td>You change a table and silently break a dashboard three layers away</td></tr>
<tr><td>The "run order" lives in someone's head</td><td>Pipelines fail the moment that person goes on holiday</td></tr>
<tr><td>Bad data slips through</td><td>Nobody notices until the Flight Director reads the wrong number on air</td></tr>
<tr><td>Documentation is a wiki that's two years stale</td><td>New engineers learn by archaeology</td></tr>
</tbody>
</table>

## 💡 The dbt idea

dbt takes the SQL you already write and puts it under engineering discipline:

- **One file per transformation.** A "model" is a `.sql` file; its name becomes a table
  or view. Nothing is copy-pasted to reuse it — you *reference* it.
- **Dependencies are declared, not remembered.** `{{ ref('silver_events') }}` tells dbt
  "build that first", and records the link in a graph. dbt works out the order.
- **Tests are code.** A test is a query that returns rows when something is wrong. Run
  `dbt test` and the pipeline refuses to advance on bad data.
- **Docs are generated from the code.** Descriptions and lineage are always in sync
  because they *are* the code.
- **Environments are configuration.** The same project runs against a sandbox or the
  real mission — no duplicated `_prod` folder.

```mermaid
flowchart TB
  subgraph before["😵 Before — 41 scripts"]
    s1["report.sql"] --> s2["report_final.sql"]
    s2 --> s3["report_final_ACTUAL.sql"]
    s1 -.-> s4["report_copy(2).sql"]
  end
  subgraph after["😌 After — one dbt project"]
    b["bronze_telemetry"] --> sv["silver_events"] --> g["gold_subsystem_health"]
  end
  style before fill:#fdecea,stroke:#b42318
  style after fill:#e4f4ec,stroke:#1f7a4d
```

## 🚫 What dbt is *not*

::: concept
dbt does **not** extract data from the spacecraft, and it does **not** load raw data
into the warehouse. That's the job of an ingestion step. dbt starts *after* the data
has landed. This whole pattern is called **ELT**: Extract, Load, then **Transform** —
and dbt is the T.
:::

That boundary matters. In our mission, a Python script (`mission-dbt/data/load_raw.py`)
does the Extract + Load: it reads the downlink CSVs into DuckDB. Everything *after*
that is dbt's territory.

```mermaid
flowchart LR
  E["Extract<br/>(download the downlink)"] --> L["Load<br/>(put it in DuckDB)"]
  L --> T["Transform<br/>⭐ dbt"]
  style T fill:#e9ecfb,stroke:#3b4cca
```

::: note
The "warehouse" here is **DuckDB**, a full SQL database that runs in a single file with
zero setup. Everything you learn transfers directly to Snowflake, BigQuery, Postgres,
or Databricks — dbt sits on top of all of them.
:::

## 🧠 Systems check

::: quiz
**1.** Which part of ELT is dbt responsible for?  
**2.** A teammate changes a source table's name. How does dbt help you notice?  
**3.** True or false: with dbt you must remember the order to run your scripts.
:::

::: checkpoint
**1.** Transform. **2.** Declared dependencies (`ref()`/`source()`) break loudly at
build time instead of silently at query time. **3.** False — dbt derives the order from
the dependency graph.
:::

Next: a rapid, mission-essential crash primer on the SQL you'll need.
