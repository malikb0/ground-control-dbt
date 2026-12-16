# 🛰️ Ground Control

**Beginner hands-on material for dbt — learn by doing, told as a mission-control story.**

![Ground Control mission patch — concentric bronze, silver and gold rings around a clean cyan signal, with ARGO-7 in orbit above and a Flight Director console GO lamp at right](../docs/hero-mission.png)

*Mission patch for the road ahead: bronze in, silver cleaned, gold out — ARGO-7 keeps her downlink live while the GO lamp warms up.*

ARGO-7 is streaming telemetry from deep space. Some of it is fine; some of it is on
fire. Your job: build the data pipeline that turns raw, messy telemetry into decisions
the Flight Director can trust — using **dbt** and **DuckDB**, all locally, no cloud.

You start knowing nothing about dbt. You finish with a layered, tested, documented,
production-ready pipeline — and the ability to explain *why* every part exists.

## What's here

| Folder | What it is |
|--------|------------|
| [`book/chapters/`](book/chapters) | The **book** — 13 chapters, one idea each (Markdown source) |
| [`book/build/handbook.html`](book/build/handbook.html) | Printable A4 **handbook** (generated) |
| [`book/build/book.md`](book/build/book.md) | GitHub-native **Markdown** edition (generated) |
| [`labs/`](labs) | Eleven runnable **notebooks** — the doing half |
| [`reference/`](reference) | [Cheat sheet](reference/cheat_sheet.md) · [Glossary](reference/glossary.md) · [Error catalogue](reference/error_catalogue.md) |
| [`dbt_project/`](dbt_project) | The dbt project the labs build |
| [`data/`](data) | Raw telemetry generator + loader + DuckDB warehouses |

## Quick start

```bash
# from the repo root
.venv/bin/python mission-dbt/data/generate_telemetry.py   # 1. make the dataset (once)
.venv/bin/python mission-dbt/data/load_raw.py             # 2. load raw into DuckDB
.venv/bin/jupyter lab mission-dbt/labs                    # 3. open 00_orientation.ipynb
```

In Jupyter, pick the **`Python (Ground Control)`** kernel and run each lab top-to-bottom.

## The map

**Read the book, run the lab.** Each lab pairs with one or more chapters.

| # | Chapter | Lab |
|---|---------|-----|
| — | [Welcome](book/chapters/00_start_here.md) | [00_orientation](labs/00_orientation.ipynb) |
| 1 | [The control-room problem](book/chapters/01_the_control_room_problem.md) | — |
| 2 | [SQL crash primer](book/chapters/02_sql_crash_primer.md) | — |
| 3 | [Your first model](book/chapters/03_your_first_model.md) | [01_first_model](labs/01_first_model.ipynb) |
| 4 | [Signal routing](book/chapters/04_signal_routing.md) | [02_signal_routing](labs/02_signal_routing.ipynb) |
| 5 | [Declaring the downlink](book/chapters/05_declaring_the_downlink.md) | [03_declaring_inputs](labs/03_declaring_inputs.ipynb) |
| 6 | [Raw capture (bronze)](book/chapters/06_stage_one_raw_capture.md) | [04_raw_capture](labs/04_raw_capture.ipynb) |
| 7 | [Cleaning the signal (silver)](book/chapters/07_cleaning_the_signal.md) | [05_cleaning_the_signal](labs/05_cleaning_the_signal.ipynb) |
| 8 | [Mission metrics (gold)](book/chapters/08_mission_metrics.md) | [06_mission_metrics](labs/06_mission_metrics.ipynb) |
| 9 | [Go / No-Go (tests)](book/chapters/09_go_no_go.md) | [07_go_no_go](labs/07_go_no_go.ipynb) |
| 10 | [The mission schematic](book/chapters/10_the_mission_schematic.md) | [08_mission_schematic](labs/08_mission_schematic.ipynb) |
| 11 | [Launch](book/chapters/11_launch.md) | [09_launch](labs/09_launch.ipynb) |
| 12 | [Deep space (beyond)](book/chapters/12_deep_space.md) | [10_deep_space](labs/10_deep_space.ipynb) |

## Clearance levels

| Level | Earned at | Meaning |
|-------|-----------|---------|
| 🛰️ Trainee | Mission 00 | You reported for duty |
| 🚀 Systems Engineer | Mission 02 | You can wire one model to another |
| 🧭 Navigator | Mission 05 | You can trace data end-to-end |
| 📡 Flight Director | Mission 07 | Your pipeline is tested and trusted |
| 👑 Mission Commander | Mission 09 | You can ship to production |

Progress is recorded in `mission-dbt/.flight_log.json` (delete it to reset).

## Rebuild the book

```bash
# from the repo root
.venv/bin/python tools/build_book.py --src mission-dbt/book/chapters      # rich A4 HTML
.venv/bin/python tools/build_markdown.py --src mission-dbt/book/chapters  # GitHub Markdown
```

The HTML is independent and richer than the Markdown; both come from the same chapters.
See [`../PLAN.md`](../PLAN.md) at the repo root for the full design.
