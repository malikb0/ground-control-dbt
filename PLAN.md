# PLAN.md — Ground Control

> Status legend: `[x]` done · `[~]` in progress · `[ ]` todo
> This file is the single source of truth for the build. Update it as work lands.

---

## 0. What we're building

**Ground Control** — fresh, beginner-first dbt learning material and a working
project — lives in the top-level [`mission-dbt/`](mission-dbt/README.md) folder.
A mission-control story over **synthetic spacecraft telemetry** — no leftovers from
the old detective tutorial or any archived legacy material.

**One source, two independent outputs:**

| Artifact | Built by | Shape |
|----------|----------|-------|
| `mission-dbt/book/build/handbook.html` | `tools/build_book.py` | rich, printable A4, no scrollbars |
| `mission-dbt/book/build/book.md` | `tools/build_markdown.py` | GitHub-native (alerts + Mermaid + tables) |
| `mission-dbt/book/build/reference.{html,md}` | both tools, `--src mission-dbt/reference` | reference set |

### Hard constraints

- **One environment:** the shared `.venv/`. No second env; no heavy new deps (we use
  `mistune`, `jinja2`, `pygments`, `mmdc` — all already present).
- **No PDF.** Print-ready HTML is the only printable target.
- **No ASCII art/tables.** Mermaid + Markdown tables + lists only.
- **Playful, witty voice.** Story-driven, visuals used wisely.
- **Everything linked** from the root `README.md`. Nothing orphaned.
- **Clean working copy.** Superseded material (the old detective tutorial and the
  archived legacy material) has been removed — the repo is Ground Control only.

## 1. Status snapshot

- [x] Ground Control theme, data model, and learning path designed
- [x] Synthetic telemetry (18,000 events) generator + DuckDB loader
- [x] `mission-dbt/dbt_project` — bronze/silver/gold + deep-space annex (macros,
      snapshots, incremental models, exposures), 5 seeds, 10 tests; `dbt build`
      passes (PASS=26 in the working repo; PASS=24 from a fresh clone, which
      lacks the gitignored scratch models), dev **and** prod
- [x] Book: 13 chapters + printable design system; HTML **and** GitHub Markdown built
- [x] Reference: cheat sheet, glossary, error catalogue (HTML + MD built)
- [x] Eleven labs authored and **all execute** (`nbtool run` → `failed: 0` ×11)
- [x] Two build tools (`build_book.py`, `build_markdown.py`)
- [x] Polish pass: **light code theme** (ink-friendly), **emoji headings** (100 in), richer
      HTML (chapter kickers, accent-bar headings, dotted-leader TOC), Contents in the
      Markdown edition, and polished lab narrative (objectives, systems checks, boss
      challenges)
- [x] Root `README.md` master index; `mission-dbt/README.md` project page
- [x] Clean working copy: removed the legacy `tutorial/` and archived `history/`
- [x] `USER_GUIDE.md` updated for Ground Control
- [x] Final pass: link-check every README path (all local links resolve)
- [x] Chapter 12 capstone lab — `10_deep_space` (macros, snapshots, incremental,
      exposures)
- [x] Optional: GitHub Pages / docs site — live (minimal scope: landing + book from `docs/`)

## 2. Design decisions (locked)

- **Theme:** Ground Control (space mission). Ranks = clearance levels
  (Trainee → Systems Engineer → Navigator → Flight Director → Commander).
- **Dataset:** synthetic mission telemetry — subsystems, channels, readings, statuses,
  with deliberate mess (aliases, mixed units, missing values, duplicate ids, orphans).
- **Naming:** top-level folder `mission-dbt`; dbt project `ground_control`; warehouses
  `mission.duckdb` / `prod_mission.duckdb`.
- **Book source syntax:** plain Markdown + Mermaid + a tiny directive layer:
  - `::: kind Title` callouts (story, concept, gotcha, try, quiz, checkpoint, note)
  - `::: cards` grids
  - ```mermaid fences
- **Callouts render as:** rich styled boxes (HTML) / native GFM alerts (Markdown).
- **Labs** are fresh notebooks under `mission-dbt/labs/`, sharing `ground_control.py`.

## 3. Learning path

| # | Chapter | Lab |
|---|---------|-----|
| 0 | Welcome to Ground Control | `00_orientation` |
| 1 | The control-room problem (why dbt) | — |
| 2 | SQL crash primer | — |
| 3 | Your first model | `01_first_model` |
| 4 | Signal routing (`ref()`) | `02_signal_routing` |
| 5 | Declaring the downlink (sources & seeds) | `03_declaring_inputs` |
| 6 | Raw capture (bronze) | `04_raw_capture` |
| 7 | Cleaning the signal (silver) | `05_cleaning_the_signal` |
| 8 | Mission metrics (gold) | `06_mission_metrics` |
| 9 | Go / No-Go (tests) | `07_go_no_go` |
| 10 | The mission schematic (docs & lineage) | `08_mission_schematic` |
| 11 | Launch (build, prod, CI) | `09_launch` |
| 12 | Deep space (macros, snapshots, incremental) | `10_deep_space` |

## 4. Data model

- `telemetry_raw` — 18,000 events: `event_id`, `event_ts`, `subsystem_raw`, `channel`,
  `reading`, `unit`, `status_raw`, `operator`, `station`, `note`.
- `subsystem_reference` — 8 subsystems: `subsystem_code`, `subsystem_name`, `criticality`.
- Seeds: `subsystem_aliases`, `status_map`, `unit_map`, `channel_specs`.
- Pipeline: bronze (faithful) → silver (normalised + joined + anomaly flag, deduped) →
  gold (`gold_subsystem_health`, `gold_channel_activity`, `gold_operator_load`).

## 5. Verification (must pass)

```bash
# pipeline
cd mission-dbt/dbt_project && ../../.venv/bin/dbt build && ../../.venv/bin/dbt build --target prod

# labs
for nb in mission-dbt/labs/*.ipynb; do nbtool validate "$nb"; done
for nb in mission-dbt/labs/*.ipynb; do nbtool run "$nb" --timeout 300; done

# book
.venv/bin/python tools/build_book.py
.venv/bin/python tools/build_markdown.py
```

After headless lab runs, delete `mission-dbt/.flight_log.json` so a learner starts fresh.

---

*Keep this plan current. If a task changes, change it here first.*
