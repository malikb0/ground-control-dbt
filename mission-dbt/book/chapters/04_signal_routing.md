# 🔗 Chapter 4 · Signal routing with `ref()`

::: story
A single model is a dead end. Missions are made of chains: raw feeds a cleaned table,
which feeds a metric. The question is how one model tells dbt "build that other one
first" — without anyone having to remember the order.
:::

The answer is `{{ ref() }}`, and it is the single most important idea in dbt.

```sql
FROM {{ ref('bronze_subsystems') }}
```

When dbt sees `ref()`, three things happen:

1. **Resolution** — it turns into the real table name in the current environment.
2. **Dependency** — it records "this model needs that one" in a graph.
3. **Lineage** — that graph gets drawn, and you can see the whole mission at a glance.

::: concept
Hard-coding `FROM bronze_subsystems` works — until someone renames the model, points at
a different schema, or runs against production. `ref()` is how dbt builds the same
project against *any* environment without edits. You never hard-code a table name again.
:::

## ⛓️ A chain of two

Say you have `bronze_subsystems`. A second model can depend on it:

```sql
-- models/silver/silver_subsystems.sql
SELECT
    subsystem_code,
    UPPER(subsystem_name) AS subsystem_name,
    criticality
FROM {{ ref('bronze_subsystems') }}
```

Run `dbt run` and dbt builds them **in the right order**, without being told:

```text
1 of 2 START sql view model main.bronze_subsystems ... [RUN]
1 of 2 OK created sql view model main.bronze_subsystems ... [OK]
2 of 2 START sql view model main.silver_subsystems ... [RUN]
2 of 2 OK created sql view model main.silver_subsystems ... [OK]
```

dbt read the `ref()`, worked backwards, and decided `bronze_subsystems` had to exist
first. That relationship *is* the pipeline.

## 🕸️ Seeing the graph

You can ask dbt to show you the neighbourhood of a model. The `+` means "and everything
it depends on":

```bash
dbt ls --select +silver_subsystems
```

```mermaid
flowchart LR
  A["source: downlink.subsystem_reference"] --> B["bronze_subsystems"]
  B --> C["silver_subsystems"]
  B --> D["silver_events"]
  C --> E["gold_subsystem_health"]
  D --> E
  style A fill:#eef1ff,stroke:#3b4cca
  style E fill:#fbf7dd,stroke:#b59a1e
```

This is **lineage**. It's not a diagram someone drew by hand and forgot to update — dbt
generates it from the `ref()` calls that are already in your code.

## 🌐 Fan-out and fan-in

One model can feed many (fan-out); many can feed one (fan-in). Because dependencies are
declared, dbt just does the right thing at both scales.

```mermaid
flowchart LR
  S["silver_events"] --> G1["gold_subsystem_health"]
  S --> G2["gold_channel_activity"]
  S --> G3["gold_operator_load"]
  style S fill:#f1f5f9,stroke:#64748b
  style G1 fill:#fbf7dd,stroke:#b59a1e
  style G2 fill:#fbf7dd,stroke:#b59a1e
  style G3 fill:#fbf7dd,stroke:#b59a1e
```

::: try
`ref()` works for **seeds** too. A small lookup CSV loaded as a seed can be referenced
like any model — `{{ ref('subsystem_aliases') }}` — which is exactly how we'll clean up
messy aliases in Chapter 7.
:::

::: gotcha
`ref()` only works **inside** dbt models. If you write `{{ ref(...) }}` in a plain SQL
tool, nothing will understand it. That's fine — dbt compiles it away before the SQL ever
reaches the database.
:::

## 🧠 Systems check

::: quiz
**1.** Name the three things `ref()` does.  
**2.** You rename a model and don't change any `ref()` calls. Does the pipeline break?  
**3.** What does `dbt ls --select +my_model` show?
:::

::: checkpoint
**1.** Resolves the name, records the dependency, draws lineage. **2.** No — because
everyone points at the *model*, not the table name. **3.** `my_model` and everything
upstream of it (its ancestors).
:::

We keep referring to `{{ source(...) }}`. Time to meet it properly — and its cousin, the
seed.
