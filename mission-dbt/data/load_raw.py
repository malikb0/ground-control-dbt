#!/usr/bin/env python
"""Load the raw Ground Control downlink into the DuckDB warehouses.

Creates `telemetry_raw` and `subsystem_reference` in both the dev and prod
warehouses, so `dbt build` has raw tables to read.

    .venv/bin/python mission-dbt/data/load_raw.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
TABLES = {
    "telemetry_raw": "telemetry_raw.csv",
    "subsystem_reference": "subsystem_reference.csv",
}


def load(db: Path) -> None:
    with duckdb.connect(str(db)) as con:
        for table, csv_name in TABLES.items():
            csv = (HERE / csv_name).as_posix()
            con.execute(
                f"CREATE OR REPLACE TABLE {table} AS "
                f"SELECT * FROM read_csv_auto('{csv}', header=true)"
            )


def main() -> None:
    for name in ("mission.duckdb", "prod_mission.duckdb"):
        load(HERE / name)
        print(f"✅ loaded raw layer into {name}")


if __name__ == "__main__":
    main()
