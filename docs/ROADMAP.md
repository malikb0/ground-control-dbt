# ROADMAP — next phase (Ground Control)

> **Planning document — created 2026-12-16. STATUS: COMPLETE — Phases 0–4 all
> executed 2026-12-16 (evidence in `WORKLOG.md` § Done). The project is public
> at <https://github.com/malikb0/ground-control-dbt>; the book lives on GitHub
> Pages at <https://malikb0.github.io/ground-control-dbt/>.** Root `PLAN.md`
> remains the source of truth for the build; this file covers what came
> after it. `WORKLOG.md` remains the session tracker (local-only — excluded
> from the public push, decision #8).

---

## Where we stopped (state snapshot)

- **Phase 0 complete (uncommitted):** root `README.md` rewritten (badges,
  hero, feature table, annotated Mermaid, quick start, structure, verify,
  honest status); hero exported to `docs/hero.png` (3600×1280) with source
  kept in-repo at `docs/hero.svg`; two Mermaid diagrams render-validated
  (learning map compacted to `flowchart LR` + per-subgraph `direction TB`).
  Verification: 26 local links, 0 broken; mermaid blocks byte-identical to
  validated sources.
- **Working tree:** `README.md` + `WORKLOG.md` modified; `docs/` untracked-new.
  Last commit: `84612df`. **The repo has no git remote** — nothing is pushed
  anywhere.
- **Toolkit gallery:** all hero artifacts purged; nothing of this work remains
  in the local design workspace or its trash.

---

## Phase 1 — Chapter 12 capstone lab ("Deep space") — ✅ EXECUTED 2026-12-16

The only missing piece of the learning path (PLAN.md §3: ch 12 → capstone).

**Scope**

- New notebook `mission-dbt/labs/10_deep_space.ipynb` (final name per lab
  convention at execution time), house style: mission brief blockquote,
  🎯 objectives, 🧠 concepts, 🏆 boss challenge, ✅ clearance award — final
  rank **Commander**.
- Content per Chapter 12: **macros**, **snapshots**, **incremental models**,
  applied to the Ground Control dbt project (new models/seeds under
  `dbt_project`, framed as a deep-space/relay-station telemetry scenario).
- Read the book Chapter 12 source first — the lab must teach what the chapter
  promises; align names and story beats.

**Technical notes (risks to verify empirically, not assumed)**

- Pinned stack: dbt-core 1.6.1 / dbt-duckdb 1.6.0 / duckdb 0.9.0. Snapshot and
  incremental strategies on DuckDB 0.9 may need adaptation (e.g. check-strategy
  snapshots; delete+insert incremental). Test early; teach what the pinned
  stack actually supports — never claim a feature that doesn't build green.
- New models must keep `dbt build` green on **dev AND prod** (prod warehouse
  starts empty — load raw first, as lab 09 demonstrates).

**Doc updates when it lands**

- `README.md`: badges + feature table "10 labs" → "11 labs"; learning-map
  Mermaid dashed "planned" C12 node → real lab (re-validate with
  `mermaid-lint --render`); learning-map table ch 12 row links the lab; Status
  section.
- `PLAN.md` §1 snapshot + §3 table; `mission-dbt/README.md` if it lists labs;
  `WORKLOG.md`.

**Verification gate (AGENTS.md §7)**

- `nbtool validate` all labs; `nbtool run` all labs → `failed: 0`;
  `dbt build` dev + prod green; then delete `mission-dbt/.flight_log.json`
  so learners start fresh.

---

## Phase 2 — License (dual, matching dbt-guide-tutorial) — ✅ EXECUTED 2026-12-16

**Findings (2026-12-16, read-only research)**

- Reference repo is **`malikb0/dbt-guide-tutorial`** (the `manikb0` owner in
  the request does not exist), public. GitHub detects its license as
  "Other"/NOASSERTION because it is a deliberate **dual-licensing** setup:

| Part | Covers | License |
|------|--------|---------|
| Content | tutorial prose, diagrams, quizzes, examples, generated pages | CC BY-NC-ND 4.0 (`LICENSE-CONTENT`) |
| Code | generator (`tools/`, `templates/`), runtime JS, CSS, package metadata | MIT (`LICENSE-CODE`) |
| Third-party assets | fonts (Inter, JetBrains Mono), Prism.js, Lucide icons | their own licenses (`THIRD-PARTY-LICENSES.md`) |

  Root `LICENSE` = human-readable summary + plain-language terms +
  "© 2026 Malik Awais" + "open an issue for broader permissions" note.
- Other public data repos (`beanstream-*`, `meta-database-engineer-capstone`,
  `falcon9-*`, `data-science-practice`, `mysql-class-updated`,
  `relational-database-engineering`, `ecommerce-data-platform-practice-project`)
  are plain MIT — but the user directive is: **match the dbt tutorial**.

**Plan for Ground Control — mirror the same structure (policy confirmed by
the user 2026-12-16: "same policy")**

- Root files: `LICENSE` (summary), `LICENSE-CONTENT` (CC BY-NC-ND 4.0 full
  text), `LICENSE-CODE` (MIT full text). **No `THIRD-PARTY-LICENSES.md`
  needed** — verified 2026-12-16: the repo bundles zero third-party assets
  (book HTML is self-contained, styled only by our own `_style.css`;
  `hero.svg` references the JetBrains Mono font *name* only and embeds
  nothing; no JS libs and no font files anywhere under `mission-dbt/`).
- Mapping (locked):
  - **Content → CC BY-NC-ND 4.0:** book chapters, reference prose, **lab
    notebooks** (lesson material — narrative and cells alike, matching how
    the tutorial treats its lessons/examples), diagrams (hero SVG/PNG,
    Mermaid), quizzes.
  - **Code → MIT:** `tools/`, `mission-dbt/data/` (generator + loader),
    `mission-dbt/labs/ground_control.py`, and the dbt project (models, seeds,
    tests, macros, snapshots) — dbt model SQL sits on the code side, matching
    how dbt-guide-tutorial treats templates/tools.
  - Copyright lines: "© 2026 Malik Awais" (content summary, match reference)
    and "Copyright (c) 2026 Malik Awais" (MIT).
- `README.md`: license badge + short License section pointing at `LICENSE`.

---

## Phase 3 — Sanitise the repo (GitHub-readiness) — ✅ EXECUTED 2026-12-16

Pre-push hygiene pass. **Nothing gets pushed or published until this gate
passes.** Executed 2026-12-16; every checklist item is complete **except the
fresh-clone sign-off, which is deferred to Phase 4** (it needs the commit to
exist first). Full findings in the WORKLOG Phase 3 report.

**Checklist**

- [x] **Secrets scan:** `nbtool secret-scan` over all tracked + new files and
      `git log -p` history → zero secrets/tokens/keys. DuckDB `profiles.yml`
      carries no credentials (local file paths only). The history diff's sole
      scan hit was the commit SHA itself (false positive).
- [x] **.gitignore audit:** coverage confirmed (`.venv/`, `*.duckdb`,
      `target/`, `.flight_log.json`, `**/.nbtool/`, `__pycache__/`, `*.pyc`,
      `.ipynb_checkpoints/`); added `WORKLOG.md` (decision #8), a global
      `*.duckdb`, and `.mmdc-cache/`. All on-disk junk verified ignored +
      untracked.
- [x] **Tracked-files audit:** `git ls-files` clean — no caches, checkpoints,
      DB files, or stray artifacts tracked. **Note:** book build outputs
      (`mission-dbt/book/build/`) are currently *ignored*, not tracked — this
      conflicts with decision #7's "commit" default; Phase 4 must reconcile.
- [x] **Local-path scrub:** absolute local paths neutralised from everything
      that will be pushed (this file's state snapshot); `WORKLOG.md` excluded
      from the push per decision #8. Working tree re-grepped clean.
      **History caveat:** `84612df` still carries local paths in two lab
      outputs (see Phase 4 note below / WORKLOG).
- [x] **Data provenance:** confirmed synthetic — `generate_telemetry.py` is
      fixed-seed deterministic (`SEED = 20260930`, `np.random.default_rng`);
      18,000 generated events across 8 subsystems; no real data anywhere.
- [x] **History & identity (report-only):** single-line history (`84612df`),
      no stray branches/stashes. Current local identity is a personal email;
      the public push will use GitHub noreply (decision #9). **Audit H:**
      `84612df` already tracks `WORKLOG.md` and carries local paths in lab
      outputs → Phase 4 likely needs a fresh initial commit, not stacking.
- [x] **Notebook hygiene:** stored outputs cleared before push (decision #10)
      — all 11 labs `clear-outputs` + `validate` OK; zero outputs /
      execution_count remain across 80 code cells.
- [x] **Fresh-clone gate — PASSED 2026-12-16** (deferred here from Phase 3,
      executed once the fresh initial commit `5d86d70` existed, and **before
      any push**): clone to `/tmp/opencode/gc-gate`; python3.10 venv +
      `requirements.txt` installed clean (pinned stack verified);
      `load_raw.py` green (dev + prod warehouses); `dbt build` dev
      **PASS=24 WARN=0 ERROR=0 SKIP=0 TOTAL=24** (the historical 27 included
      3 gitignored scratch models that exist only in the original working
      repo); `dbt debug` all checks passed; lab `00_orientation` headless
      **passed: 5 failed: 0** (`_kernel_ok()` is warn-only — the user
      kernelspec points at the original `.venv`, the lab still ran fully
      against the clone's own paths, proven by the clone-side
      `.flight_log.json`; kernelspec never swapped).

**Output:** a short sanitisation report (what was scanned, what changed,
fresh-clone result) appended to WORKLOG before Phase 4 starts.

---

## Phase 4 — GitHub repo + Pages — ✅ EXECUTED 2026-12-16

**Execution record (2026-12-16, on explicit user authorization):**

- **Fresh single initial commit `5d86d70`** (decision #6 — the user chose this
  over per-phase stacking): 79 files, 35,062 insertions; author `Malik Awais
  <105550806+malikb0@users.noreply.github.com>` set **repo-local only**
  (decision #9; global git config untouched). `84612df` was discarded — it
  tracked `WORKLOG.md` and carried local paths in lab outputs; it is now
  unreachable from branches (deliberately not gc'd). `WORKLOG.md` untracked
  (decision #8; the local file stays). Book build outputs committed
  (decision #7): the `mission-dbt/book/build/` ignore rule was removed and
  the artifacts regenerated — all four byte-identical to source.
- **Repo:** <https://github.com/malikb0/ground-control-dbt> — **public**,
  topics: `dbt`, `duckdb`, `data-engineering`, `jupyter`, `tutorial`,
  `medallion-architecture`. Push verified (`ls-remote` = local HEAD).
- **Pages (decision #5 — minimal scope):** published from the `docs/` folder
  of `main` → <https://malikb0.github.io/ground-control-dbt/> — landing
  `index.html` (self-contained: inline CSS, system fonts, zero external
  assets) + `book/handbook.html` + `book/reference.html` (the handbook copy's
  `../reference/*.md` links rewritten to `reference.html#anchors` so the Pages
  tree stands alone); `.nojekyll` in place. Pages build `built` in 29 s;
  landing, book, reference, and hero image (Pages + raw GitHub) all verified
  HTTP 200.
- **Sequencing:** the fresh-clone gate (Phase 3 sign-off) passed **before**
  the repo was created or anything was pushed.

**Original plan (kept for reference):**

**State (then):** `gh` CLI authenticated as **malikb0**; local repo had **no
remote**; `main` was at `84612df` plus uncommitted Phase 0 work.

**Precondition:** Phase 3 sanitisation gate passed. The one Phase 3 item left
open is the **fresh-clone sign-off**, deferred to here — it needs the commit to
exist first.

**History finding (Phase 3 audit H, 2026-12-16):** commit `84612df` already
tracks `WORKLOG.md` and carries absolute local paths in the committed outputs
of two lab notebooks (`00_orientation`, `01_first_model`). Stacking new commits
on it would publish that history. This repo has precedent (history was reset
once before), so Phase 4 should likely create a **fresh single initial commit**
from the sanitised working tree instead of stacking — **a decision for the
user; no history rewrite without an explicit request.** When committing, also
set the GitHub-noreply identity (the current local git config uses a personal
email).

**Steps (each needs explicit user go-ahead at execution time)**

1. Commit Phase 0 work (`README.md`, `WORKLOG.md`, `docs/hero.png`,
   `docs/hero.svg`, and this roadmap) — repo-style commit message.
2. Commit Phase 1 (capstone) and Phase 2 (license) — per-phase commits
   (default) or squashed; decision point.
3. Decide repo **name** (keep `data_eng_dbt`, or e.g. `ground-control-dbt` —
   decision point) and **visibility** (public recommended: matches every other
   learning repo, and Phase 2 makes it safe).
4. `gh repo create` → add remote → push `main`.
5. Enable GitHub Pages. Scope decision point:
   - **Minimal (default):** publish the built book HTML
     (`mission-dbt/book/build/handbook.html`) behind a landing `index.html`;
     repo `docs/` folder is a natural Pages source; add `.nojekyll`.
   - **Fuller (dbt-guide-tutorial style):** 404.html, sitemap.xml, robots.txt,
     GitHub Actions workflow rebuilding the book on push — optional, more work.
6. Verify: Pages URL serves landing + book; README image/links resolve on
   GitHub.

---

## Order & rationale

**Phase 1 → 2 → 3 → 4.** The capstone is content that should be in the first
push; the license must exist **before** the repo goes public (a public repo
without a license is all-rights-reserved by default); and the sanitisation
gate (Phase 3) must pass before anything is pushed or published.

## Open decisions (confirm at next session start)

| # | Decision | Default if no preference |
|---|----------|--------------------------|
| 1 | Capstone lab number/name | **Resolved 2026-12-16:** `10_deep_space.ipynb` (built) |
| 2 | dbt model SQL: code or content for licensing | **Resolved 2026-12-16:** code (MIT) — "same policy" confirmed |
| 3 | GitHub repo name | **Resolved 2026-12-16:** `ground-control-dbt` |
| 4 | Repo visibility | Public |
| 5 | Pages scope: minimal book publish vs full Actions site | **Resolved 2026-12-16:** minimal — `docs/` on `main` (landing + book + reference, `.nojekyll`); no Actions rebuild |
| 6 | Commit granularity for Phases 0–3 | **Resolved 2026-12-16:** fresh single initial commit `5d86d70` — the user chose this over per-phase stacking (it would have published `84612df`'s WORKLOG + local paths) |
| 7 | Book build outputs (`mission-dbt/book/build/`): commit or ignore + rebuild in CI | **Resolved 2026-12-16:** commit — ignore rule removed; artifacts regenerated and verified byte-identical to source |
| 8 | `WORKLOG.md` in the public push? (references local-only paths) | **Resolved 2026-12-16:** exclude from push; keep local (added to `.gitignore`; Phase 4 untracks it) |
| 9 | Commit identity for the public push | **Resolved 2026-12-16:** GitHub noreply (`105550806+malikb0@users.noreply.github.com`) |
| 10 | Clear stored notebook outputs before push? | **Resolved 2026-12-16:** clear — outputs cleared 2026-12-16 (all 11 labs) |

## Execution notes

- Standing user instruction: keep the main thread thin; drive work through
  **subagents**; load the relevant skill before using visual tools.
- **Never commit/push without an explicit request** — this plan is not that
  request; Phase 4 steps become explicit when the user says go.
- All AGENTS.md §7 verification gates apply to Phase 1; mermaid changes must
  pass `mermaid-lint --render`; after headless lab runs, reset
  `mission-dbt/.flight_log.json`.