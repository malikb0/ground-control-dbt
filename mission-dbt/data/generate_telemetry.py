#!/usr/bin/env python
"""Generate the *Ground Control* mission dataset.

All data produced here is synthetic: ARGO-7, her subsystems, ground stations and
operators are fiction — no real-world data appears anywhere.

Deterministic (fixed seed) so every learner sees the same telemetry — and the same
messy real-world problems. Produces two CSVs next to this file:

    subsystem_reference.csv  — clean lookup: one row per spacecraft subsystem
    telemetry_raw.csv        — the downlink: one row per telemetry event (deliberately messy)

The mess is the lesson: alias spellings, mixed units, inconsistent status codes,
missing readings, duplicate ids, and a few events from an unknown subsystem.

    .venv/bin/python mission-dbt/data/generate_telemetry.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20260930

# canonical subsystem -> (display name, criticality, [(channel, unit, nominal_min, nominal_max)])
SUBSYSTEMS = {
    "ENG":  ("Propulsion",      "CRITICAL", [("thrust", "kN", 40, 60), ("chamber_temp", "degC", 200, 320)]),
    "NAV":  ("Navigation",      "HIGH",     [("star_tracker", "arcsec", 0, 15), ("gyro_drift", "deg/h", 0, 0.05)]),
    "COMMS": ("Communications", "HIGH",     [("signal_strength", "dBm", -90, -60), ("bitrate", "kbps", 100, 900)]),
    "PWR":  ("Power",           "CRITICAL", [("bus_voltage", "V", 26, 29), ("battery_temp", "degC", 0, 35)]),
    "LIFE": ("Life Support",    "CRITICAL", [("o2_pct", "%", 19, 23), ("co2_ppm", "ppm", 300, 5000)]),
    "SCI":  ("Science Payload", "LOW",      [("detector_temp", "K", 70, 95), ("data_rate", "Mbps", 1, 40)]),
    "THERM": ("Thermal",        "MED",      [("radiator_temp", "degC", -40, 60)]),
    "GNC":  ("Guidance",        "HIGH",     [("attitude_err", "deg", 0, 1.5)]),
}

# how the downlink *actually* spells each subsystem (the alias problem)
ALIASES = {
    "ENG": ["ENG", "eng", "Engine", "E-01", "Prop"],
    "NAV": ["NAV", "nav", "Nav", "N-1"],
    "COMMS": ["COMMS", "comms", "Comm", "C-2"],
    "PWR": ["PWR", "pwr", "power", "Power"],
    "LIFE": ["LIFE", "Life Support", "life", "LSS"],
    "SCI": ["SCI", "sci", "Payload"],
    "THERM": ["THERM", "thermal", "Therm"],
    "GNC": ["GNC", "gnc", "Guidance"],
}

# raw status spellings -> we will clean these into NOMINAL / WARNING / CRITICAL
STATUS_SPELLINGS = {
    "NOMINAL": ["OK", "ok", "NOM", "NOMINAL", "nominal", "green", ""],
    "WARNING": ["WARN", "warning", "Warn", "caution"],
    "CRITICAL": ["CRIT", "crit", "FAULT", "fault", "ERROR", "red"],
}
# inverted, with weights: mostly nominal
STATUS_CHOICES = (
    [("NOMINAL", s) for s in STATUS_SPELLINGS["NOMINAL"]]
    + [("WARNING", s) for s in STATUS_SPELLINGS["WARNING"]]
    + [("CRITICAL", s) for s in STATUS_SPELLINGS["CRITICAL"]]
)

OPERATORS = ["RA", "MKO", "J. Vega", "T. Anand", "s.liu", "PARKER", "park", "", "M. Okafor"]
STATIONS = ["ST-1", "st1", "Station 1", "ST-2", "ST-3", "st_3", "", "S-4"]
NOTES = ["", "", "", "sensor glitch", "recalibrated", "??", "auto", "crew check", "noisy channel"]


def main() -> None:
    rng = np.random.default_rng(SEED)

    # ---------------------------------------------------------------- reference
    ref_path = HERE / "subsystem_reference.csv"
    with ref_path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["subsystem_code", "subsystem_name", "criticality"])
        for code, (name, crit, _) in SUBSYSTEMS.items():
            w.writerow([code, name, crit])

    # ---------------------------------------------------------------- telemetry
    n = 18_000
    codes = list(SUBSYSTEMS)
    tel_path = HERE / "telemetry_raw.csv"
    # a handful of duplicate ids to teach uniqueness
    base_ids = [f"EVT-{i:07d}" for i in range(n)]
    dup_positions = rng.choice(n, size=40, replace=False)
    for pos in dup_positions:
        if pos + 1 < n:
            base_ids[pos + 1] = base_ids[pos]

    with tel_path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "event_id", "event_ts", "subsystem_raw", "channel",
            "reading", "unit", "status_raw", "operator", "station", "note",
        ])
        for i in range(n):
            code = codes[rng.integers(len(codes))]
            name, _crit, channels = SUBSYSTEMS[code]
            channel, unit, lo, hi = channels[rng.integers(len(channels))]

            anomaly = rng.random() < 0.08
            if anomaly:
                # out of range, either high or low
                span = hi - lo
                reading = round(
                    float(hi + span * rng.uniform(0.05, 0.5)) if rng.random() < 0.7
                    else float(lo - span * rng.uniform(0.05, 0.4)), 3,
                )
                sev = "CRITICAL" if rng.random() < 0.4 else "WARNING"
            else:
                reading = round(float(rng.uniform(lo, hi)), 3)
                sev = "NOMINAL"

            # mixed units: sometimes the Euro-style spelling of the same unit
            shown_unit = unit
            if rng.random() < 0.18:
                shown_unit = {"degC": "C", "V": "volts", "%": "pct", "kbps": "kbit/s"}.get(unit, unit)

            spellings = [sp for can, sp in STATUS_CHOICES if can == sev]
            raw_status = rng.choice(spellings) if spellings else ""
            # 1.5% genuinely missing status
            if rng.random() < 0.015:
                raw_status = ""

            # 2% missing reading
            reading_out = "" if rng.random() < 0.02 else reading

            # occasionally an unknown subsystem code -> an orphan event
            subsystem_raw = rng.choice(ALIASES[code])
            if rng.random() < 0.004:
                subsystem_raw = rng.choice(["X9", "UNKNOWN", "sensor-7"])

            event_ts = (
                f"2026-{rng.integers(3, 9):02d}-{rng.integers(1, 29):02d}"
                f"T{rng.integers(0, 24):02d}:{rng.integers(0, 60):02d}:{rng.integers(0, 60):02d}"
            )
            w.writerow([
                base_ids[i], event_ts, subsystem_raw, channel,
                reading_out, shown_unit, raw_status,
                rng.choice(OPERATORS), rng.choice(STATIONS), rng.choice(NOTES),
            ])

    print(f"✅ wrote {ref_path.name}  ({len(SUBSYSTEMS)} subsystems)")
    print(f"✅ wrote {tel_path.name}  ({n:,} events, {len(dup_positions)} duplicate ids injected)")


if __name__ == "__main__":
    main()
