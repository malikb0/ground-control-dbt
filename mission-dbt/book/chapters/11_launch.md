# 🚀 Chapter 11 · Launch

::: story
Your pipeline builds, is tested, and is documented — on your machine. Now it has to run
when nobody's watching, against the real mission, repeatably. Three moves: one command
that does everything, a separate production warehouse, and a robot that checks every
change.
:::

## ⌨️ One command: `dbt build`

`dbt build` runs **seeds, models, and tests in dependency order**, and stops the moment
something fails:

```bash
dbt build
```

Why this order matters: seeds must load before models that `ref()` them; a test on
`silver_events` must run before gold reads it. dbt derives all of that from the graph you
built with `ref()`. One command, whole pipeline, correct order.

::: concept
`dbt build` is the difference between "I ran some scripts" and "the pipeline is a single
reproducible operation". Given the same repo and the same raw data, `dbt build` produces
the same result — every time, on any machine.
:::

## 🏭 Two warehouses: dev and prod

The project has two targets, defined in `profiles.yml`:

```yaml
ground_control:
  outputs:
    dev:
      type: duckdb
      path: ../data/mission.duckdb       # where you experiment
    prod:
      type: duckdb
      path: ../data/prod_mission.duckdb  # where the mission runs
  target: dev
```

Same models, same tests, **different database**:

```bash
dbt build --target prod
```

::: gotcha
A production warehouse starts **empty** — it has no raw tables yet. Sources are not
created by dbt. Before building prod you must load the raw layer there too:

```bash
.venv/bin/python mission-dbt/data/load_raw.py   # loads dev AND prod raw tables
```

Forgetting this is the single most common "it worked on dev" moment.
:::

```mermaid
flowchart LR
  R["one dbt project<br/>+ one set of models"] --> D["dev warehouse<br/>mission.duckdb"]
  R --> P["prod warehouse<br/>prod_mission.duckdb"]
  style R fill:#e9ecfb,stroke:#3b4cca
  style D fill:#f1f5f9,stroke:#64748b
  style P fill:#e4f4ec,stroke:#1f7a4d
```

## 🤖 A robot that checks every change

Production projects run the build on every pull request, so broken data never reaches
the fleet. A minimal GitHub Actions workflow:

```yaml
# .github/workflows/ground_control.yml
name: dbt build

on:
  push:
    branches: [main]
  pull_request:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
      - run: pip install -r requirements.txt
      - name: Load raw layer
        run: python mission-dbt/data/load_raw.py
      - name: Build + test against prod
        working-directory: mission-dbt/dbt_project
        run: dbt build --target prod
```

The key line is `dbt build --target prod`: the same project, gated automatically. A
failing test blocks the merge. Quality stops being a hope and becomes a habit.

## ♻️ Reproducibility, proven

The final drill: delete the build artefacts and rebuild from code alone.

```bash
rm -rf target/          # or: dbt clean
dbt build --target prod
```

Every seed loads, every model builds, every test passes — in the correct order — with no
human deciding what runs when. That is a pipeline.

## 🧠 Systems check

::: quiz
**1.** What three things does `dbt build` do, and in what order relative to each other?  
**2.** Why do you have to load raw data into prod separately?  
**3.** What is the one-line CI command that guards the fleet?
:::

::: checkpoint
**1.** Seeds, models, and tests — in dependency order derived from `ref()`.
**2.** dbt doesn't create sources; the ingestion step has to load the production raw
layer first. **3.** `dbt build --target prod`.
:::

The pipeline is live. One last chapter: the tools that take you further.
