# 🔤 Glossary

Plain-English definitions for every mission word. In alphabetical order.

**accepted_values** — A generic test that fails if a column contains a value outside an
allowed list. Used for things like `status_clean` ∈ {NOMINAL, WARNING, CRITICAL, UNKNOWN}.

**adapter** — The plugin that connects dbt to a specific database. Ours is `dbt-duckdb`;
there are adapters for Snowflake, BigQuery, Postgres, and more.

**compiled SQL** — What your model becomes after dbt renders all the Jinja and `ref()`s.
`dbt compile` writes it to `target/compiled/` so you can read exactly what will run.

**DAG** — Directed acyclic graph. The dependency map dbt builds from your `ref()` and
`source()` calls. "Acyclic" means no loops: data always flows one way.

**dbt** — Data build tool. A command-line tool that turns SQL `SELECT`s into a managed,
tested, documented pipeline. It handles the T in ELT.

**dbt_project.yml** — The project's main config file: its name, folder paths, and
default settings like the materialization for each folder.

**docs block** — A reusable chunk of Markdown (written with `{% docs %}`) that can be
referenced from many columns' descriptions with `{{ doc('...') }}`.

**downlink** — The stream of data sent from the spacecraft to ground. In our project,
the `downlink` *source* points at the raw telemetry tables.

**ELT** — Extract, Load, Transform. Modern data pattern: load raw data first, then
transform it *inside* the warehouse. dbt does the T.

**ephemeral** — A materialization that stores nothing. The model is inlined as a CTE
into the models that `ref()` it. Good for intermediate steps.

**exposure** — A declaration of something *downstream* of dbt that uses your data (a
dashboard, a notebook, another team's model). Extends lineage past your project.

**generic test** — A built-in, reusable test (`unique`, `not_null`, `accepted_values`,
`relationships`) declared in YAML.

**incremental model** — A materialization that appends only new rows since the last run
instead of rebuilding. For large, append-only data.

**Jinja** — The templating language inside dbt. It gives you `{{ ref() }}`, `{{ config() }}`,
loops, conditionals, and macros. Jinja is rendered *before* the SQL runs.

**lineage** — The graph of how data flows through your project, from sources to gold.

**macro** — A reusable Jinja function that expands into SQL. Like a custom SQL helper.

**manifest** — `target/manifest.json`: a machine-readable description of everything in
your project (nodes + dependencies). `dbt docs` and lineage are built from it.

**materialization** — How dbt persists a model: `view`, `table`, `ephemeral`, or
`incremental`.

**model** — A `.sql` file in `models/`. Its filename becomes the table or view name.
The basic unit of dbt.

**not_null** — A generic test that fails if a column contains NULLs.

**profile / target** — `profiles.yml` holds connection settings. A *target* is one named
output (`dev`, `prod`). You pick one with `--target`.

**ref()** — `{{ ref('model_name') }}`. References another model or seed, resolves the
real table name, and records the dependency. The heart of dbt.

**relationships** — A generic test that fails if a value has no match in another model's
column (a foreign-key check).

**seed** — A small CSV in `seeds/` that dbt loads into the warehouse with `dbt seed`.
Good for small reference data that belongs in version control.

**singular test** — A custom `.sql` file in `tests/` that returns rows when something is
wrong.

**snapshot** — A mechanism that records how a table's rows change over time (slowly
changing dimensions), giving you history the source doesn't keep.

**source()** — `{{ source('downlink', 'telemetry_raw') }}`. References a raw table that
dbt did not create, declared in a `sources.yml` file.

**staging / bronze / silver / gold** — Layered naming for pipelines. *Bronze* = raw
faithful copy; *silver* = cleaned and joined; *gold* = metrics ready for decisions.

**surrogate key** — An artificial unique key for a row (often a hash of natural keys),
created when the source has no single unique column.

**target/** — dbt's build output folder: compiled SQL, the manifest, and the docs site.
Safe to delete; regenerate with `dbt build` or `dbt docs generate`.

**test** — A query that returns rows when something is wrong. No rows = pass. Two kinds:
generic (in YAML) and singular (a `.sql` file).

**unique** — A generic test that fails if a column has duplicate values.

**var** — A project variable, referenced with `{{ var('name') }}`, settable from the
command line or `dbt_project.yml`.

**view** — A materialization that stores the query, not the rows. Always fresh, cheap to
build, recomputed on every read.

**warehouse** — The database where your data lives. Ours is DuckDB, a single-file SQL
database; the same code runs on cloud warehouses unchanged.
