# AGENTS.md — working in this repository

Guidance for AI agents (and humans) operating in `data_eng_dbt`. Read this before
editing anything.

---

## 1. What this repo is

A learning repo for **dbt (data build tool)**, built around the **Ground Control**
material: a mission-control story over synthetic spacecraft telemetry, using the
**medallion** architecture (bronze → silver → gold).

| Path | What it is |
|------|------------|
| `mission-dbt/` | 🛰️ **Ground Control** — the material: 13-chapter book + 11 labs + reference |
| `mission-dbt/dbt_project/` | The dbt project the labs build (models, seeds, tests, docs) |
| `mission-dbt/data/` | Telemetry generator + DuckDB loader + raw CSVs |
| `mission-dbt/book/` | Book Markdown source + the `tools/` build outputs |
| `mission-dbt/labs/` | The eleven Jupyter labs + shared `ground_control.py` kit |
| `tools/` | `build_book.py` (printable HTML) + `build_markdown.py` (GitHub MD) |
| `USER_GUIDE.md` | Full human-facing setup / run / troubleshooting guide |
| `PLAN.md` | The build plan / source of truth |
| `.venv/` | Single shared Python environment |
| `requirements.txt` | Pinned dependencies for `.venv` |

The repo root **is** a git repo. Commit only when explicitly asked.

---

## 2. Environment invariants (do not break these)

- **Python 3.10.12.** `dbt-core==1.6.1` will not install on 3.12+.
- **One venv:** `.venv/` at the repo root. Never create a second environment.
- Pinned stack: `dbt-core==1.6.1`, `dbt-duckdb==1.6.0`, `duckdb==0.9.0`,
  plus `pandas`, `numpy`, `plotly`, `jupyterlab`, `notebook`, `ipywidgets`.
- Jupyter kernel name: **`dbt-ground-control`** (display name `Python (Ground Control)`).
- dbt binary: `.venv/bin/dbt`. Prefer the absolute path over relying on `PATH`.

To recreate the environment, see `USER_GUIDE.md` §2.

---

## 3. How to work with notebooks (IMPORTANT)

**Never read or edit a raw `.ipynb` file** — it is escaped JSON and easy to corrupt.
Use the `nbtool` CLI.

```bash
nbtool outline FILE                       # cheap map of cells
nbtool show FILE REF                      # read one cell (REF = 0, id:xxxx, match:text)
nbtool append FILE --type code|markdown -c content.py
nbtool set    FILE REF -c content.py      # replace a cell
nbtool patch  FILE REF --find A --replace B
nbtool from-script OUT.ipynb script.py    # build a notebook from a percent script
nbtool validate FILE                      # must pass after edits
nbtool run    FILE --timeout 300          # execute headless; check passed/failed
```

Content for cells is **always supplied via `--content FILE`**, never inline.

After editing notebooks, always:
1. `nbtool validate FILE`
2. `nbtool run FILE --timeout 300` and confirm `failed: 0`.

The labs run top-to-bottom and build on each other: later labs query tables the earlier
labs create. If you change one lab, re-run it and every later lab to keep state
consistent.

### Function-tool ↔ CLI mapping (they are NOT 1:1)

The MCP/function tools are **read-only**. All cell **writes** happen through the
`nbtool` CLI in bash, and the two surfaces use different names. Map them explicitly:

| Function tool | Equivalent CLI command |
|---------------|------------------------|
| `nbtool_outline` | `nbtool outline FILE` |
| `nbtool_show` | `nbtool show FILE REF` |
| `nbtool_validate_notebook` | `nbtool validate FILE` |
| `nbtool_check_syntax` | `nbtool check FILE` (**one** file; globs rejected) |
| `nbtool_run_notebook` | `nbtool run FILE` |
| `nbtool_repair_notebook` | `nbtool repair FILE` |
| `nbtool_html_to_md` | `nbtool html-to-md FILE` (build-dependent); `to-md` is notebooks only |
| — *no function tool exists* — | `nbtool set` / `patch` / `insert` / `append` / `delete` / `move` / `from-script` |

⚠️ `nbtool check_syntax` is **not** a CLI command — the CLI calls it `check`. If bash
isn't available, you can **read** notebooks but you **cannot edit them**.

### `nbtool` gotchas (learned the hard way)

- **Writes are CLI-only.** The MCP `nbtool_*` tools are read-only. Creating / appending /
  editing cells must go through the `nbtool` CLI in bash, and cell content **must** be
  supplied as a file passed with `--content FILE` (no inline text). `--content -` reads
  from stdin.
- **`nbtool check` takes ONE file.** It rejects globs/multiple args. Loop per file, e.g.
  `for nb in mission-dbt/labs/0*.ipynb; do nbtool validate "$nb"; done`.
- **`nbtool to-md` writes beside the input** (predictable `.md` + `.nbmeta.json`), which
  can collide with existing files — a later `rm *.md` can swallow a tracked file. Use
  the MCP `nbtool_html_to_md` for HTML, and mind `to-md` output paths.
- **Backups litter the tree.** `nbtool` writes `.nbtool/backups/**` next to edited
  files. `**/.nbtool/` is gitignored — never blanket `git add -A` without checking
  `git status`, or you'll stage hundreds of `.bak` files.
- **Harmless noise:** `[IPKernelApp] WARNING | Kernel is running over TCP without
  encryption` appears on every `nbtool run`; it is not an error — check the final
  `passed: N failed: M` line instead.
- **Targeted edits:** `nbtool set FILE "match:some text" --content f.py` replaces the
  cell containing that text — far safer than editing raw JSON.

---

## 4. Running dbt

The Ground Control project has its own `dbt_project.yml` and `profiles.yml` (dev + prod
DuckDB targets). Run from the project directory:

```bash
cd mission-dbt/dbt_project
../../.venv/bin/dbt debug
../../.venv/bin/dbt run
../../.venv/bin/dbt test
../../.venv/bin/dbt build                 # dev: seed + run + test
../../.venv/bin/dbt build --target prod   # prod warehouse
```

The labs drive dbt through the shared **mission kit** in
`mission-dbt/labs/ground_control.py`: a helper module exposes `run_dbt()`,
`write_model()`, `query()`, and `award_xp()`. Reuse that kit; don't invent a new one.

### Reloading raw data

```bash
.venv/bin/python mission-dbt/data/load_raw.py   # (re)loads raw CSVs into mission.duckdb
```

Raw tables: `telemetry_raw` (18,000 events) and `subsystem_reference` (8 subsystems).
**Production is a separate, initially-empty warehouse** — raw tables must be loaded into
it before `dbt build --target prod` (lab 09 shows this).

---

## 5. Data facts (so lessons stay truthful)

- `telemetry_raw` has **18,000** events across **8** subsystems.
- The downlink is **deliberately messy**: subsystem aliases, mixed units (`C` vs
  `celsius`), missing values, duplicate `event_id`s, and orphan subsystem codes. This
  mess is the teaching material — do not "pre-clean" it.
- Cleaning happens in **silver**: `silver_telemetry_clean` (ephemeral) joins the
  `subsystem_aliases`, `status_map`, and `unit_map` seeds and sets an `is_anomaly` flag;
  `silver_events` dedupes and exposes it.
- Gold aggregates per subsystem / channel / operator (`gold_subsystem_health`,
  `gold_channel_activity`, `gold_operator_load`).

---

## 6. Material style / voice (keep it consistent)

The material is intentionally **story-driven and playful**, not a dry reference:

- Theme: **Ground Control**, a space mission. Clearance levels (ranks): Trainee →
  Systems Engineer → Navigator → Flight Director → Commander.
- Each lab: story hook → a runnable win → **clearance award** → a "boss challenge".
- Use **Mermaid** for diagrams (never ASCII art) and **Plotly** for charts.
- Include **break-it labs** — learners should cause a failure on purpose.
- Progress persists in `mission-dbt/.flight_log.json` (`award_xp(points, ...)`).
  **Delete this file to reset a learner.**
- Keep British/neutral spelling in prose consistent with existing text.

---

## 7. Verification checklist before finishing any change

```bash
# 1. Environment still sane
.venv/bin/dbt --version

# 2. Every notebook is structurally valid and executes
for nb in mission-dbt/labs/0*.ipynb; do nbtool validate "$nb"; done
for nb in mission-dbt/labs/0*.ipynb; do nbtool run "$nb" --timeout 300; done

# 3. dbt project builds and tests clean (dev + prod)
cd mission-dbt/dbt_project
../../.venv/bin/dbt build
../../.venv/bin/dbt build --target prod
```

Expected end state: both `mission.duckdb` and `prod_mission.duckdb` contain the seeds,
both bronze models, `silver_events`, and the three gold tables.

---

## 8. Gotchas

- If a lab notebook prints 🚨 "WRONG KERNEL", it's not on `dbt-ground-control`.
- `IO Error: Could not set lock on file` → a DuckDB connection is still open; restart
  the kernel / close connections, then retry.
- `Catalog Error: Table ... does not exist` → raw layer not loaded; run `load_raw.py`.
- `nbtool run` needs the `dbt-ground-control` kernelspec; re-register if missing (see
  `USER_GUIDE.md`).
- After executing notebooks headless, **reset `mission-dbt/.flight_log.json`** so a
  learner doesn't start with all clearance already unlocked.
- Never commit unless explicitly asked. `.venv/`, `*.duckdb`, `target/`, and
  `.flight_log.json` are gitignored on purpose.