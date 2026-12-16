# 🛰️ Ground Control

**Learn dbt by running a space mission's data pipeline.**

[![Live site](https://img.shields.io/badge/live-malikb0.github.io%2Fground--control--dbt-4f8cff?logo=githubpages&logoColor=white)](https://malikb0.github.io/ground-control-dbt)
[![Python 3.10.12](https://img.shields.io/badge/Python-3.10.12-3776AB)](https://www.python.org/downloads/release/python-31012/)
[![dbt 1.6](https://img.shields.io/badge/dbt-1.6-FF694B)](https://docs.getdbt.com/)
[![DuckDB 0.9.0](https://img.shields.io/badge/DuckDB-0.9.0-F2A42B)](https://duckdb.org/docs/)
[![11 labs](https://img.shields.io/badge/labs-11-brightgreen)](mission-dbt/labs/)
[![18,000 telemetry events](https://img.shields.io/badge/telemetry-18,000_events-blueviolet)](mission-dbt/data/)
[![License: content CC BY-NC-ND 4.0 · code MIT](https://img.shields.io/badge/license-CC%20BY--NC--ND%204.0%20%C2%B7%20MIT-lightgrey)](LICENSE)

![Ground Control mission pipeline — ARGO-7, messy amber downlink, bronze/silver/gold gates, Flight Director console calling GO](docs/hero.png)

*One messy downlink in, mission-ready gold out: ARGO-7's noisy amber signal, three medallion gates, and a Flight Director who can finally call GO — no cloud account required.*

---

## What is this

**Ground Control** is a complete, self-contained, hands-on learning material and a
working project built around **dbt** (data build tool) as a mission-control story —
you learn by doing: you are the data team behind the ARGO-7 satellite, turning its
raw, deliberately messy telemetry into decisions the Flight Director can trust.
Everything runs locally — no cloud, no warehouse to provision — and you finish with
a layered, tested, documented, production-ready pipeline you can explain end to end.

*Flight-data notice: ARGO-7 and her crew are fiction, and all 18,000 telemetry events
are synthetic — generated from a fixed seed, with the messiness injected on purpose.
No real-world data is used anywhere in this material.*

| | |
|---|---|
| 🛰️ **Theme & stack** | A space-mission story built on **dbt-core 1.6**, **dbt-duckdb** and **DuckDB** — fully local |
| 📖 **Content** | **13 book chapters** (one idea each) + **11 Jupyter labs** (the doing half) |
| 📡 **Data** | **18,000 synthetic, deliberately messy telemetry events** across **8 fictional subsystems** — aliases, mixed units, missing values, duplicate ids, orphan codes |
| 📚 **Outputs** | One book source, two builds: a **printable A4 HTML handbook** and a **GitHub-native Markdown edition** |
| 🏭 **Warehouses** | Dual **dev / prod** DuckDB warehouses — you practise shipping to production, not just building |

New to dbt? Start at chapter 0 / lab 00 — the material assumes nothing but curiosity.
Full setup, reset and troubleshooting live in [`USER_GUIDE.md`](USER_GUIDE.md).

## The mission pipeline

```mermaid
flowchart LR
    TR[("telemetry_raw<br/>18,000 events")]
    SR[("subsystem_reference<br/>8 subsystems")]
    MESS["Deliberately messy — the teaching material<br/>aliases · mixed units · missing values<br/>duplicate event_ids · orphan codes"]

    subgraph BRONZE["Bronze — faithful capture"]
        BT["bronze_telemetry"]
        BS["bronze_subsystems"]
    end

    subgraph SILVER["Silver — normalised and flagged"]
        STC["silver_telemetry_clean<br/>(ephemeral)"]
        SE["silver_events<br/>deduped + is_anomaly"]
    end

    subgraph GOLD["Gold — mission metrics"]
        GSH["gold_subsystem_health"]
        GCA["gold_channel_activity"]
        GOL["gold_operator_load"]
    end

    SEEDS{{"seeds: subsystem_aliases<br/>status_map · unit_map"}}

    TR --> BT
    SR --> BS
    TR -.-> MESS
    BT --> STC
    BS --> STC
    SEEDS --> STC
    STC --> SE
    SE --> GSH
    SE --> GCA
    SE --> GOL
```

The pipeline follows **medallion discipline** — each layer has exactly one job:

- **Bronze — faithful capture.** Land the raw downlink exactly as it arrived. No
  cleaning, no opinions: the warehouse should look like the antenna.
- **Silver — normalise, dedupe, flag.** Join the `subsystem_aliases`, `status_map`
  and `unit_map` seeds, collapse duplicate `event_id`s, and raise one `is_anomaly`
  flag. Every cleaning decision lives here, in the open.
- **Gold — mission metrics.** Aggregate what the Flight Director actually reads:
  subsystem health, channel activity, operator load.

And the key teaching point: **the mess is deliberate.** Aliases, mixed units, missing
values, duplicate ids and orphan subsystem codes are the syllabus — silver is where
you learn to fight them on purpose.

## Learning map

```mermaid
flowchart LR
    subgraph TRAIN["Trainee"]
        direction TB
        C0["Ch 0 · Welcome<br/>lab 00_orientation"]
        C1["Ch 1 · The control-room problem"]
        C2["Ch 2 · SQL crash primer"]
        C0 --> C1 --> C2
    end

    subgraph ENG["Systems Engineer"]
        direction TB
        C3["Ch 3 · Your first model<br/>lab 01_first_model"]
        C4["Ch 4 · Signal routing<br/>lab 02_signal_routing"]
        C5["Ch 5 · Declaring the downlink<br/>lab 03_declaring_inputs"]
        C3 --> C4 --> C5
    end

    subgraph NAV["Navigator"]
        direction TB
        C6["Ch 6 · Raw capture (bronze)<br/>lab 04_raw_capture"]
        C7["Ch 7 · Cleaning the signal (silver)<br/>lab 05_cleaning_the_signal"]
        C8["Ch 8 · Mission metrics (gold)<br/>lab 06_mission_metrics"]
        C6 --> C7 --> C8
    end

    subgraph FD["Flight Director"]
        direction TB
        C9["Ch 9 · Go / No-Go (tests)<br/>lab 07_go_no_go"]
        C10["Ch 10 · Mission schematic (docs)<br/>lab 08_mission_schematic"]
        C9 --> C10
    end

    subgraph CMD["Mission Commander"]
        direction TB
        C11["Ch 11 · Launch (build, prod, CI)<br/>lab 09_launch"]
        C12["Ch 12 · Deep space<br/>lab 10_deep_space"]
        C11 --> C12
    end

    TRAIN --> ENG --> NAV --> FD --> CMD
```

Clearance rises with the chapters — Trainee → Systems Engineer → Navigator → Flight
Director → Commander. **Read the chapter, run the lab:**

| # | Chapter | Lab |
|---|---------|-----|
| 0 | [Welcome to Ground Control](mission-dbt/book/chapters/00_start_here.md) | [00_orientation](mission-dbt/labs/00_orientation.ipynb) |
| 1 | [The control-room problem (why dbt)](mission-dbt/book/chapters/01_the_control_room_problem.md) | — |
| 2 | [SQL crash primer](mission-dbt/book/chapters/02_sql_crash_primer.md) | — |
| 3 | [Your first model](mission-dbt/book/chapters/03_your_first_model.md) | [01_first_model](mission-dbt/labs/01_first_model.ipynb) |
| 4 | [Signal routing (`ref()`)](mission-dbt/book/chapters/04_signal_routing.md) | [02_signal_routing](mission-dbt/labs/02_signal_routing.ipynb) |
| 5 | [Declaring the downlink (sources & seeds)](mission-dbt/book/chapters/05_declaring_the_downlink.md) | [03_declaring_inputs](mission-dbt/labs/03_declaring_inputs.ipynb) |
| 6 | [Raw capture (bronze)](mission-dbt/book/chapters/06_stage_one_raw_capture.md) | [04_raw_capture](mission-dbt/labs/04_raw_capture.ipynb) |
| 7 | [Cleaning the signal (silver)](mission-dbt/book/chapters/07_cleaning_the_signal.md) | [05_cleaning_the_signal](mission-dbt/labs/05_cleaning_the_signal.ipynb) |
| 8 | [Mission metrics (gold)](mission-dbt/book/chapters/08_mission_metrics.md) | [06_mission_metrics](mission-dbt/labs/06_mission_metrics.ipynb) |
| 9 | [Go / No-Go (tests)](mission-dbt/book/chapters/09_go_no_go.md) | [07_go_no_go](mission-dbt/labs/07_go_no_go.ipynb) |
| 10 | [The mission schematic (docs & lineage)](mission-dbt/book/chapters/10_the_mission_schematic.md) | [08_mission_schematic](mission-dbt/labs/08_mission_schematic.ipynb) |
| 11 | [Launch (build, prod, CI)](mission-dbt/book/chapters/11_launch.md) | [09_launch](mission-dbt/labs/09_launch.ipynb) |
| 12 | [Deep space (macros, snapshots, incremental)](mission-dbt/book/chapters/12_deep_space.md) | [10_deep_space](mission-dbt/labs/10_deep_space.ipynb) |

## Quick start

1. **Set up the environment** — one shared `.venv/` at the repo root (Python 3.10.12
   is required: `dbt-core==1.6.1` will not install on 3.12+). Full instructions in
   [`USER_GUIDE.md` §2](USER_GUIDE.md#2-the-environment).

2. **Load the raw downlink** into both DuckDB warehouses:

   ```bash
   .venv/bin/python mission-dbt/data/load_raw.py
   ```

   *(The raw CSVs ship with the repo; want freshly generated telemetry instead? Run
   `mission-dbt/data/generate_telemetry.py` first.)*

3. **Drive dbt yourself** (optional — the labs do this for you):

   ```bash
   cd mission-dbt/dbt_project
   ../../.venv/bin/dbt debug                      # config + connection check
   ../../.venv/bin/dbt build                      # seed + run + test → dev warehouse
   ../../.venv/bin/dbt build --target prod        # …and the production warehouse
   ```

4. **Run the labs** in Jupyter, on the **`Python (Ground Control)`** kernel
   (id `dbt-ground-control`):

   ```bash
   .venv/bin/jupyter lab mission-dbt/labs
   ```

   Open [`00_orientation.ipynb`](mission-dbt/labs/00_orientation.ipynb) and run each
   notebook top-to-bottom. Clearance progress is saved automatically — delete
   `mission-dbt/.flight_log.json` to reset.

## Project structure

```text
data_eng_dbt/
├── mission-dbt/               # 🛰️ Ground Control — the whole material
│   ├── README.md              #    project landing page
│   ├── book/                  #    chapters (Markdown source) + build/ (generated book)
│   ├── labs/                  #    11 Jupyter labs + shared ground_control.py kit
│   ├── dbt_project/           #    the dbt project: models, seeds, tests (bronze→silver→gold)
│   ├── data/                  #    telemetry generator + loader + raw CSVs + the two warehouses
│   └── reference/             #    cheat sheet, glossary, error catalogue
├── tools/                     # book builders: build_book.py (HTML) · build_markdown.py (MD)
├── docs/                      # hero image & project assets
├── .venv/                     # the single shared Python environment (gitignored)
├── USER_GUIDE.md              # setup, launch, reset, troubleshooting
├── PLAN.md                    # build plan — source of truth for the learning path
├── AGENTS.md                  # working notes for AI agents in this repo
├── WORKLOG.md                 # living project tracker
├── requirements.txt           # pinned Python dependencies for .venv
└── README.md                  # you are here
```

## Verify

Everything here is checkable. From the repo root:

```bash
# 1. the pipeline builds and tests clean — dev and prod
cd mission-dbt/dbt_project && ../../.venv/bin/dbt build && ../../.venv/bin/dbt build --target prod
```

```bash
# 2. every lab is valid and executes
for nb in mission-dbt/labs/*.ipynb; do nbtool validate "$nb"; done
for nb in mission-dbt/labs/*.ipynb; do nbtool run "$nb" --timeout 300; done
```

```bash
# 3. the book rebuilds from source
.venv/bin/python tools/build_book.py
.venv/bin/python tools/build_markdown.py
```

> After headless lab runs, delete `mission-dbt/.flight_log.json` so a learner
> starts with clearance locked, not unlocked.

## Status

**Complete and verified:**

- ✅ Complete package: **13 chapters + 11 labs**; every lab executes cleanly
  (`nbtool run` → `failed: 0`).
- ✅ dbt project (bronze → silver → gold + deep-space annex: macros, snapshots,
  incremental models, exposures; 5 seeds, 10 tests) — `dbt build` passes on
  **both** the dev and the prod warehouse.
- ✅ Book built in both formats — printable A4 HTML and GitHub Markdown — plus the
  reference set (cheat sheet, glossary, error catalogue).
- ✅ Labs share one kit ([`ground_control.py`](mission-dbt/labs/ground_control.py))
  with a real wrong-kernel guard.
- ✅ **Docs site live:** minimal GitHub Pages publish — landing page + the built
  book at https://malikb0.github.io/ground-control-dbt/, served from `docs/`,
  rebuilt on push.

**Known backlog (honest gaps):**

- ⏳ Optional Pages extensions (404 page, sitemap, CI auto-rebuild of the book)
  — not started.

## License

Dual-licensed — the same policy as the author's dbt tutorial:

| Part | License |
|------|---------|
| **Content** — book chapters, reference prose, lab notebooks, diagrams, quizzes | [CC BY-NC-ND 4.0](LICENSE-CONTENT) |
| **Code** — build tools, data generator/loader, lab kit, the dbt project | [MIT](LICENSE-CODE) |

Plain-language terms in [`LICENSE`](LICENSE). © 2026 Malik Awais — need
broader permissions? Open an issue.

---

*Everything runs locally: dbt Core + DuckDB. Just you, the data, and the truth.*