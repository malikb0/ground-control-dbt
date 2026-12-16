# 🛰️ Chapter 0 · Welcome to Ground Control

::: story
**DATE:** 2026-09-30 · **MISSION:** ARGO-7 · **STATUS:** nominal… mostly.  
ARGO-7 is 480 million kilometres out and talking to us in a language made of
numbers. Some of those numbers are fine. Some are on fire. The difference between a
successful mission and a very expensive firework is whether anyone can *trust the
telemetry*. That's your job now. Welcome to the console.
:::

::: story Flight-data notice
ARGO-7, her subsystems, ground stations and operators are fiction, and all 18,000
telemetry events are synthetic — generated from a fixed seed, with the messiness
injected on purpose. No real-world data is used anywhere in this material.
:::

You are the new **flight-data engineer** at Ground Control. The spacecraft streams
**telemetry** — one row for every reading from every subsystem: propulsion, power,
navigation, life support, comms. The data arrives noisy, inconsistently labelled, and
occasionally just… missing. Your mission: build the pipeline that turns that raw
downlink into **decisions the Flight Director can act on**.

The tool you'll use is **dbt** (data build tool). By the end of this book you'll have
built a complete, tested, documented data pipeline — and you'll understand *why* each
piece exists, not just which buttons to press.

## 🏗️ What you're actually building

Every serious data pipeline moves through the same three stages. In mission-speak:

::: cards
- 🛰️ Raw → Bronze | The downlink, captured faithfully. Aliases, mixed units, gaps and all. No opinions yet.
- 🧹 Clean → Silver | Normalised, typed, joined. One trusted table of events with a single `is_anomaly` flag.
- 📊 Gold → Mission reports | Small, fast tables: anomaly rates per subsystem, per channel, per operator.
:::

```mermaid
flowchart LR
  A["📡 Downlink<br/>raw telemetry"] --> B["🥉 Bronze<br/>faithful copy"]
  B --> C["🥈 Silver<br/>clean + joined"]
  C --> D["🥇 Gold<br/>mission metrics"]
  D --> E["📊 Decisions"]
  style A fill:#eef1ff,stroke:#3b4cca
  style B fill:#fbf3e8,stroke:#b07d3a
  style C fill:#f1f5f9,stroke:#64748b
  style D fill:#fbf7dd,stroke:#b59a1e
  style E fill:#e4f4ec,stroke:#1f7a4d
```

::: concept
**A data pipeline is just a series of transformations.** Raw goes in one end, a
trusted answer comes out the other. dbt is the machinery in the middle — and the point
of this book is that it makes that machinery *visible, testable, and reproducible*.
:::

## 🧭 How to use this book

This book is the **theory half**. The **lab half** is a set of runnable notebooks in
`mission-dbt/labs/`. Read a chapter, then run the matching lab. Repeat.

| You want to… | Go to |
|--------------|-------|
| Understand *why* any of this exists | Chapters 1–2 |
| Start doing | `mission-dbt/labs/00_orientation.ipynb` |
| Look up a command mid-mission | [`mission-dbt/reference/cheat_sheet.md`](../reference/cheat_sheet.md) |
| Decode a strange word | [`mission-dbt/reference/glossary.md`](../reference/glossary.md) |
| Fix a scary error | [`mission-dbt/reference/error_catalogue.md`](../reference/error_catalogue.md) |

::: try
Open the printable **Workbook** (`mission-dbt/book/build/workbook.html`) in a second window
while you work through the labs. It's the same steps on paper — no scrolling back and
forth in a notebook.
:::

## 🎖️ Clearance levels

This material is a progression. Each mission raises your clearance. There's no grade —
just a flight log that records how far you've come (stored locally in
`mission-dbt/.flight_log.json`).

| Clearance | Earned at | What it means |
|-----------|-----------|----------------|
| 🛰️ Trainee | Mission 00 | You've reported for duty |
| 🚀 Systems Engineer | Mission 02 | You can wire one model to another |
| 🧭 Navigator | Mission 05 | You can trace data end-to-end |
| 📡 Flight Director | Mission 07 | Your pipeline is tested and trusted |
| 👑 Mission Commander | Mission 09 | You can ship it to production |

## ☝️ The one rule of the console

::: gotcha
Nobody at Ground Control trusts a number they can't trace. "It looks right" has ended
missions. By the end of this material, every number in your gold layer will have a
straight line of evidence back to the raw downlink — and an automated check that it
still means what you think it means.
:::

Ready? Turn the page. We start with the problem that created dbt in the first place.
