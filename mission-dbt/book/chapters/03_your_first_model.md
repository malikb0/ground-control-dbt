# 🧱 Chapter 3 · Your first model

::: story
You've got SQL in your head and a database full of telemetry. Now you give it a name,
a home, and a place in the pipeline. In dbt, that home is called a **model**.
:::

## 🧱 What a model actually is

A **model** is a `.sql` file in the `models/` folder. You write a `SELECT`. dbt wraps it
in the correct `CREATE VIEW` (or `CREATE TABLE`) for you and gives the resulting object
the **same name as the file**.

::: concept
You never write `CREATE`, `INSERT`, or `DROP` in a dbt model. You write *what the data
should look like*, and dbt handles *how* to create it. This is the shift from writing
scripts to declaring transformations.
:::

Here's a model called `bronze_subsystems.sql`. Its name means it will create
`bronze_subsystems` in the warehouse:

```sql
-- models/bronze/bronze_subsystems.sql
SELECT
    subsystem_code,
    subsystem_name,
    criticality
FROM {{ source('downlink', 'subsystem_reference') }}
```

That `{{ source(...) }}` bit is Jinja — a templating language — and we'll cover it in
**Chapter 5**. For now read it as "the raw `subsystem_reference` table".

## ▶️ Running it

From the project folder:

```bash
dbt run
```

dbt compiles your SQL, sends it to DuckDB, and reports what it built:

```text
1 of 1 OK created sql view model main.bronze_subsystems ... [OK in 0.16s]
```

Read that line like an engineer:

- **`1 of 1`** — one model was scheduled.
- **`view`** — the *materialization* (more below).
- **`main.bronze_subsystems`** — schema `.` name, the name taken from the filename.
- **`[OK]`** — it worked.

Then confirm the data is real, not just a green tick:

```sql
SELECT * FROM bronze_subsystems;
```

## 🧊 Materializations — the big choice

A model's **materialization** decides *how* dbt stores the result. This is the most
important concept in this chapter.

| Materialization | What dbt does | Great for | Watch out |
|-----------------|---------------|-----------|-----------|
| `view` | Stores the **query**, not the rows | Freshness, zero storage, raw layers | Recomputed on every query |
| `table` | Runs the query and **stores the rows** | Dashboards, heavy aggregations | Can go stale between runs |
| `ephemeral` | Doesn't store anything — inlines as a CTE | Intermediate steps | Can't be queried directly |
| `incremental` | Adds new rows since last run | Huge tables | More moving parts |

```mermaid
flowchart LR
  Q["Your SELECT"] --> M{materialization?}
  M -->|view| V["a saved query<br/>(always fresh)"]
  M -->|table| T["saved rows<br/>(fast to read)"]
  M -->|ephemeral| E["a CTE<br/>(no object at all)"]
  style V fill:#e9ecfb,stroke:#3b4cca
  style T fill:#fbf7dd,stroke:#b59a1e
  style E fill:#f1f5f9,stroke:#64748b
```

You set the default in `dbt_project.yml`:

```yaml
models:
  ground_control:
    +materialized: view
```

…and override it per model when you need to:

```sql
{{ config(materialized='table') }}
SELECT ...
```

::: try
The mission project defaults everything to `view`. That's a deliberate choice: raw and
cleaned data should stay fresh. We only switch to `table` at the gold layer, where speed
matters more than freshness. You'll feel why in **Chapter 8**.
:::

## 🗂️ Naming and folders

dbt doesn't make you arrange models in folders — but your future self will thank you:

```text
models/
├── bronze/     raw layer
├── silver/     cleaned + joined
└── gold/       metrics for decisions
```

The folder is for humans. The **filename** is what becomes the table name.

::: gotcha
There's no "save as" and no running order. If you rename a model file, the old database
object can linger. Run `dbt run` (dbt rebuilds under the new name) and clean up stale
objects if needed. Names are identity in dbt — choose them carefully.
:::

## 🧠 Systems check

::: quiz
**1.** Where does the name of the produced table come from?  
**2.** Which materialization stores no object at all?  
**3.** You want a dashboard query to be instant. Which materialization, and what do you
give up?
:::

::: checkpoint
**1.** The model's filename. **2.** `ephemeral`. **3.** `table` — you trade freshness
(it's as of the last `dbt run`) for read speed.
:::

One model is a start. Real pipelines are *chains*. Next: how models reference each other.
