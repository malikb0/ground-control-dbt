# User Guide

How to set up, launch, and run everything in this repository using one shared Python
environment.

> 🚦 **New here? Start with the root [`README.md`](README.md).** The main material is
> **Ground Control** in [`mission-dbt/`](mission-dbt/README.md) — a mission-control
> story that teaches dbt from zero. This file is the operator's manual: environment,
> launch, reset, troubleshooting.

---

## 1. What's in this repo

| Path | What it is |
|------|------------|
| `mission-dbt/` | 🛰️ **Ground Control** — the main material: book + eleven labs + reference (start here) |
| `mission-dbt/dbt_project/` | The dbt project the labs build (`ground_control`) |
| `mission-dbt/book/` | The book's Markdown source + generated printable HTML / Markdown |
| `.venv/` | The **single shared** Python environment (dbt + Jupyter + DuckDB) |
| `requirements.txt` | Pins for that environment |
| `PLAN.md` | What's being built and why (the build roadmap) |

Everything runs **locally**. No cloud account, no warehouse to provision.

---

## 2. The environment

- **Python:** 3.10.12 (required — `dbt-core==1.6.1` does not support 3.12+)
- **Location:** `.venv/` at the repo root
- **Contains:** `dbt-core 1.6.1`, `dbt-duckdb 1.6.0`, `duckdb 0.9.0`, `pandas`, `numpy`,
  `plotly`, `jupyterlab`, `notebook`, `ipywidgets`

### Recreate it from scratch (only if needed)

```bash
cd /path/to/data_eng_dbt
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip setuptools wheel
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ipykernel install --user --name dbt-ground-control --display-name "Python (Ground Control)"
```

### Verify it

```bash
.venv/bin/dbt --version        # should print dbt-core 1.6.1 + duckdb plugin
.venv/bin/jupyter kernelspec list   # should list "dbt-ground-control"
```

---

## 3. Launch the Ground Control project

```bash
cd /path/to/data_eng_dbt
.venv/bin/python mission-dbt/data/generate_telemetry.py   # build the dataset (once)
.venv/bin/python mission-dbt/data/load_raw.py             # load raw telemetry into DuckDB
.venv/bin/jupyter lab mission-dbt/labs
```

In JupyterLab:

1. Open `mission-dbt/labs/00_orientation.ipynb`.
2. Pick the **`Python (Ground Control)`** kernel in the top-right picker.
3. Run cells top-to-bottom with **Shift+Enter**.

### The two halves

- **Book** — read `mission-dbt/book/chapters/` (or the printable handbook,
  `mission-dbt/book/build/handbook.html`).
- **Labs** — run `mission-dbt/labs/00_orientation.ipynb` → `10_deep_space.ipynb` in order.

Clearance progress is saved to `mission-dbt/.flight_log.json` (delete it to reset).

### Rebuild the printable book

```bash
.venv/bin/python tools/build_book.py --src mission-dbt/book/chapters      # rich A4 HTML
.venv/bin/python tools/build_markdown.py --src mission-dbt/book/chapters  # GitHub Markdown
```

---

## 4. Running the examples / dbt by hand

You never *have* to use the notebook buttons — the notebooks are just wrappers around
the standard dbt CLI. To drive the Ground Control project yourself:

```bash
cd /path/to/data_eng_dbt/mission-dbt/dbt_project

../../.venv/bin/dbt debug                 # check the connection + config
../../.venv/bin/dbt ls                    # list models, seeds, sources, tests
../../.venv/bin/dbt run                   # build models (dev target)
../../.venv/bin/dbt test                  # run the data-quality tests
../../.venv/bin/dbt build                 # seed + run + test in dependency order
../../.venv/bin/dbt build --target prod   # build the production warehouse
../../.venv/bin/dbt docs generate && ../../.venv/bin/dbt docs serve
```

The two warehouses live in `mission-dbt/data/` and are chosen by
`mission-dbt/dbt_project/profiles.yml` (`dev` vs `prod`).

---

## 5. Reset the project

To wipe the project state and start over:

```bash
cd /path/to/data_eng_dbt

# 1. Reload the raw telemetry into a fresh warehouse
rm -f mission-dbt/data/mission.duckdb mission-dbt/data/prod_mission.duckdb
.venv/bin/python mission-dbt/data/load_raw.py

# 2. Clear your clearance progress
rm -f mission-dbt/.flight_log.json

# 3. (Optional) reset the dbt models to the starting point — easiest is to
#    re-run the labs in order, which recreates every file.
```

---

## 6. Troubleshooting

| Symptom | Fix |
|---------|-----|
| Mission kit raises `RuntimeError: ... .venv must exist` | You opened the notebook outside the repo, or launched Jupyter from elsewhere. `cd` to the repo root and relaunch. |
| 🚨 "WRONG KERNEL" in `00_orientation` | Switch the notebook kernel to **`Python (Ground Control)`**. |
| `dbt: command not found` | Use the full path `../../.venv/bin/dbt`, or activate the venv: `source .venv/bin/activate`. |
| `Catalog Error: Table ... does not exist` | The raw layer isn't loaded. Run `.venv/bin/python mission-dbt/data/load_raw.py`. |
| `IO Error: Could not set lock on file` | A DuckDB connection is still open. Restart the kernel (Kernel ▸ Restart) and re-run. |
| Charts don't display | Make sure you picked the venv kernel; `plotly` is installed in it. |
| Kernel `dbt-ground-control` missing | Re-run the `ipykernel install` command in section 2. |

---

## 7. Quick reference — dbt commands you'll learn

| Command | What it does |
|---------|--------------|
| `dbt debug` | Validate config + connection |
| `dbt init` | Scaffold a new project |
| `dbt seed` | Load `seeds/*.csv` into the warehouse |
| `dbt run` | Build models |
| `dbt compile` | Render Jinja → SQL without executing |
| `dbt test` | Run data-quality tests |
| `dbt build` | seed + run + test, in dependency order |
| `dbt docs generate` | Build the docs site + catalog |
| `dbt docs serve` | Serve the interactive lineage site |
| `dbt ls` | List nodes (models/sources/tests) |
| `dbt clean` | Remove `target/` and `dbt_packages/` |
