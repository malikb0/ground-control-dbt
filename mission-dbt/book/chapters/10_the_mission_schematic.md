# 🗺️ Chapter 10 · The mission schematic

::: story
Every mission has a schematic on the wall — but on most teams that schematic is a
whiteboard photo from 2019, and the documentation is a wiki nobody updates. dbt flips
this: **the docs are generated from the code**, so they can never drift.
:::

## 📝 Descriptions in `schema.yml`

You already met `schema.yml` for tests. The same file carries descriptions — one per
model, one per column:

```yaml
models:
  - name: silver_events
    description: >
      Clean, typed telemetry joined to subsystem metadata. One row per event,
      with a single is_anomaly flag.
    columns:
      - name: is_anomaly
        description: True when the reading is out of range or the status is not NOMINAL.
```

These aren't comments. dbt reads them and builds a browsable site from them.

## ♻️ Reusable definitions with docs blocks

Some terms appear everywhere. Write them once in a Markdown file and reference them:

```markdown
{% docs is_anomaly %}
True when a reading falls outside its nominal range, or its status is not NOMINAL.
{% enddocs %}
```

```yaml
      - name: is_anomaly
        description: '{{ doc("is_anomaly") }}'
```

Change the definition once; it updates everywhere it's used. That's how you stop
definitions from quietly diverging across a project.

## 🗺️ Generate the schematic

```bash
dbt docs generate
```

This writes a catalog and a manifest describing every model, seed, source, and test —
**and every dependency dbt discovered from your `ref()` and `source()` calls**. That last
part is the magic: the lineage graph isn't drawn by hand.

```bash
dbt docs serve
```

That opens a searchable site at `http://localhost:8080` with a clickable lineage graph.
Trace `gold_subsystem_health` all the way back to the raw downlink:

```mermaid
flowchart LR
  A["source: downlink.telemetry_raw"] --> B["bronze_telemetry"]
  B --> C["silver_telemetry_clean<br/>(ephemeral)"]
  AL["seed: subsystem_aliases"] --> C
  C --> D["silver_events"]
  D --> E["gold_subsystem_health"]
  style E fill:#fbf7dd,stroke:#b59a1e
```

::: concept
This is **impact analysis**. Before you change `silver_events`, you can see exactly what
depends on it. If a test upstream of it is dropped, the graph makes the change arrive in
front of you — instead of surprising you in production at 2 a.m.
:::

::: try
Add a description to `gold_subsystem_health` and its `subsystem_code` column, re-run
`dbt docs generate`, and find your words in the site. Then follow the lineage graph from
gold back to the raw source. That graph is your schematic, and it's always current.
:::

::: gotcha
`dbt docs generate` reads your *compiled* project, so run it after your models exist.
If a model is missing from the docs, it usually means dbt didn't parse it — check for a
typo or a bad `ref()`.
:::

## 🧠 Systems check

::: quiz
**1.** Where do model descriptions live?  
**2.** What generates the lineage graph — a person or a tool?  
**3.** What is lineage actually useful for day to day?
:::

::: checkpoint
**1.** In `schema.yml` (and reusable docs blocks), version-controlled with the code.
**2.** dbt, from your `ref()` and `source()` calls. **3.** Impact analysis — knowing
what breaks when you change something.
:::

Everything works, is tested, and is documented. Time to take it to the fleet.
