# 📡 Chapter 5 · Declaring the downlink

::: story
There are two raw tables in the warehouse: `telemetry_raw` and `subsystem_reference`.
They arrived from an ingestion script and, right now, nothing in dbt knows they exist.
If someone renames one, your models break *silently*. Let's fix that with a chain of
custody.
:::

## 📡 Sources: naming the outside world

dbt can't create raw tables — they come from outside. But it can *declare* them. You list
them once in a YAML file, then reference them with `{{ source() }}`:

```yaml
# models/sources.yml
version: 2

sources:
  - name: downlink
    description: Raw telemetry as received from the spacecraft.
    schema: main
    tables:
      - name: telemetry_raw
        description: One row per telemetry event, exactly as transmitted.
      - name: subsystem_reference
        description: Canonical list of spacecraft subsystems.
```

Now a model reads from the declared source:

```sql
SELECT subsystem_code, subsystem_name, criticality
FROM {{ source('downlink', 'subsystem_reference') }}
```

::: concept
Declaring sources buys you four things: **lineage** (raw tables appear in the graph),
**testability** (you can test a source's columns), **documentation** (the raw layer gets
described), and **safety** (the reference is checked at build time). It's the difference
between "some table that just exists" and a named, tracked input.
:::

```mermaid
flowchart LR
  S["source: downlink.telemetry_raw"] --> B["bronze_telemetry"]
  S2["source: downlink.subsystem_reference"] --> B2["bronze_subsystems"]
  style S fill:#eef1ff,stroke:#3b4cca
  style S2 fill:#eef1ff,stroke:#3b4cca
```

## 🌱 Seeds: small CSVs, version-controlled

Some reference data is small, changes rarely, and belongs *in the repo* alongside your
SQL — not in the warehouse. That's a **seed**: a CSV in `seeds/` that dbt loads as a
table.

Our mission has four:

| Seed | What it fixes |
|------|----------------|
| `subsystem_aliases.csv` | maps messy spellings (`ENG`, `eng`, `Prop`, `E-01`) to `ENG` |
| `status_map.csv` | maps `ok`, `NOM`, `green` → `NOMINAL`, and so on |
| `unit_map.csv` | maps `C`, `volts`, `pct`, `kbit/s` to canonical units |
| `channel_specs.csv` | the nominal range for every subsystem + channel |

Load them with:

```bash
dbt seed
```

That creates real tables — `subsystem_aliases`, `status_map`, `unit_map`,
`channel_specs` — which models can `ref()` like anything else.

::: try
Open `seeds/subsystem_aliases.csv`. It's just a two-column CSV: `alias,subsystem_code`.
Because it lives under version control, every change to how we interpret the downlink is
reviewable in a pull request. That's the point of a seed.
:::

## ⚖️ Source vs seed vs model

It helps to be precise about the three kinds of input:

| Thing | Lives where | Created by | Referenced with |
|-------|-------------|------------|-----------------|
| **Source** | your warehouse (outside dbt) | an ingestion tool | `{{ source('downlink', 'telemetry_raw') }}` |
| **Seed** | `seeds/*.csv` in your repo | `dbt seed` | `{{ ref('subsystem_aliases') }}` |
| **Model** | `models/*.sql` | `dbt run` | `{{ ref('bronze_telemetry') }}` |

::: gotcha
Seeds are for *small* reference data. Loading an 18,000-row telemetry file as a seed
would work, but it's slow and it isn't what seeds are for — that's a source. Rule of
thumb: if a human might edit it like a config file, seed it; if a machine sends it, make
it a source.
:::

## 🧠 Systems check

::: quiz
**1.** What do you declare a raw table as, if dbt can't create it?  
**2.** How is a seed referenced — `source()` or `ref()`?  
**3.** Give one thing declaring a source buys you that a hard-coded table name doesn't.
:::

::: checkpoint
**1.** A source. **2.** `ref()` — after `dbt seed` loads it, it's a table like any
model. **3.** Any of: lineage, testability, documentation, build-time name checking.
:::

With inputs declared, we can finally build the first real layer of the pipeline.
