"""Shared helpers for the Ground Control labs.

Import once at the top of a lab notebook:

    import sys
    from pathlib import Path
    _root = next(p for p in (Path.cwd().resolve(), *Path.cwd().resolve().parents)
                 if (p / ".venv" / "bin" / "dbt").exists())
    sys.path.insert(0, str(_root / "mission-dbt" / "labs"))
    from ground_control import *

Then `run_dbt`, `query`, `write_model`, and `award` are available.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import duckdb


def _find_root() -> Path:
    here = Path.cwd().resolve()
    for parent in (here, *here.parents):
        if (parent / ".venv" / "bin" / "dbt").exists():
            return parent
    raise RuntimeError("Run this notebook from inside the data_eng_dbt repo (needs .venv).")


ROOT = _find_root()
PROJECT = ROOT / "mission-dbt" / "dbt_project"
DEV_DB = ROOT / "mission-dbt" / "data" / "mission.duckdb"
PROD_DB = ROOT / "mission-dbt" / "data" / "prod_mission.duckdb"
FLIGHT_LOG = ROOT / "mission-dbt" / ".flight_log.json"
DBT = Path(sys.executable).with_name("dbt")

CLEARANCES = [
    (0, "🛰️ Trainee"),
    (2, "🚀 Systems Engineer"),
    (5, "🧭 Navigator"),
    (7, "📡 Flight Director"),
    (9, "👑 Mission Commander"),
]


def run_dbt(*args, target: str = "dev") -> subprocess.CompletedProcess:
    """Run a dbt command against the mission project and show its output."""
    cmd = [str(DBT), *args, "--target", target,
           "--project-dir", str(PROJECT), "--profiles-dir", str(PROJECT)]
    print("$ dbt " + " ".join(args) + f"   (target={target})")
    print("─" * 60)
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=PROJECT)
    print(proc.stdout)
    if proc.returncode != 0:
        print(proc.stderr)
    return proc


def write_model(relpath: str, sql: str) -> Path:
    """Save a file under models/ — a model, sources.yml, or schema.yml."""
    path = PROJECT / "models" / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(sql.strip() + "\n")
    print(f"📝 wrote models/{relpath}")
    return path


def query(sql: str, db: Path | None = None):
    """Run read-only SQL against the mission warehouse; returns a DataFrame."""
    with duckdb.connect(str(db or DEV_DB), read_only=True) as con:
        return con.execute(sql).df()


def read_log() -> dict:
    return json.loads(FLIGHT_LOG.read_text()) if FLIGHT_LOG.exists() else {"missions": []}


def award(mission: int, note: str = "") -> dict:
    """Log a completed mission and report the current clearance level."""
    log = read_log()
    log.setdefault("missions", [])
    if mission not in log["missions"]:
        log["missions"].append(mission)
    FLIGHT_LOG.write_text(json.dumps(log, indent=2))
    clearance = [c for level, c in CLEARANCES if mission >= level][-1]
    print(f"✅ Mission {mission:02d} logged — clearance: {clearance}" + (f" · {note}" if note else ""))
    return log


def _kernel_ok() -> bool:
    """True when the running kernel's Python is this repo's shared .venv."""
    try:
        return Path(sys.prefix).samefile(ROOT / ".venv")
    except OSError:
        return False


if _kernel_ok():
    print("🧰 Ground Control kit ready")
else:
    print("🚨 WRONG KERNEL — Ground Control labs must run on the")
    print("   'dbt-ground-control' kernel (display name 'Python (Ground Control)').")
    print(f"   Current interpreter: {sys.executable}")
    print("   Jupyter: top-right kernel menu ▸ Change kernel ▸ 'Python (Ground Control)'.")
print(f"   project  : {PROJECT}")
print(f"   warehouse: {DEV_DB}")
