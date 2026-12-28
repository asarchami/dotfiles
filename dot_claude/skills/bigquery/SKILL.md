---
name: bigquery
description: Explore and query Google BigQuery in this environment — list datasets/tables, inspect schema and partitioning, sample or preview table data, search for tables/columns by keyword, and run SQL with dry-run cost estimates. ALWAYS use this skill whenever the user (or you) needs to look at BigQuery data — even if they don't say "BigQuery" explicitly: "check the X dataset", "what tables are in Y", "how many rows in Z", "look at this table's schema", "sample this table", "run this .bqsql file", "how much would this query cost". Do NOT run `bq` CLI commands or write ad-hoc google-cloud-bigquery snippets instead of this skill's tool — use the bundled bq_tool.py so cost estimates, partition-aware sampling, and the destructive-statement guard stay consistent. Any SQL that mutates data (DELETE, UPDATE, DROP, TRUNCATE, ALTER, MERGE, CALL, INSERT, or CREATE OR REPLACE) requires explicit user confirmation before it runs — this skill's tool enforces that.
---

# BigQuery

Replaces the old `bq-mcp-server` (a separately compiled Go binary registered as a
stdio MCP server). That server had to be built, kept running, and reconnected by
hand after every sleep/wake cycle — not worth it just to get a destructive-SQL
guardrail. This skill gets the same guardrail and the same exploration ergonomics
(partition-aware sampling, dry-run cost estimates, JSON output) from one script you
run with Bash, using credentials you already have (Application Default Credentials
— same as `bq`/`gcloud`).

## The tool

`scripts/bq_tool.py` wraps `google-cloud-bigquery`. Run it with the project's venv
Python if you're in `/Users/sarchama/Projects/queries` (`venv/bin/python3` —
`google-cloud-bigquery` is already installed there); otherwise use `python3` and
install on demand (`pip install google-cloud-bigquery`) if the import fails.

```
python3 scripts/bq_tool.py <command> [options]
```

Every command prints one JSON object to stdout: `{"data": ..., "usage": {...}}` on
success (metadata-only calls get `"note"` instead of `"usage"` since no query job
ran), or `{"error": "..."}` with a non-zero exit code on failure.

Commands:

| Command | What it does |
|---|---|
| `list-datasets [--project P]` | List datasets in a project |
| `list-tables --dataset D [--project P]` | List tables/views in a dataset |
| `dataset-info --dataset D [--project P]` | Dataset metadata: location, labels, expiration |
| `schema --table T [--project P]` | Schema, row/byte counts, partitioning + an `exploration_hint`, JSON column paths |
| `preview --table T [--limit N]` | Sequential first rows from storage (not a query job — free) |
| `sample --table T [--columns c1,c2] [--pct P] [--limit N] [--partition-scope auto\|lookback\|latest_partition\|none] [--lookback-days N]` | `TABLESAMPLE SYSTEM` read; auto-applies a recent-partition predicate on time-partitioned tables |
| `search --keyword K [--dataset D] [--region R]` | Find tables/columns by name via `INFORMATION_SCHEMA` |
| `query --sql SQL \| --file path.bqsql [--dry-run] [--max-results N] [--confirm-destructive]` | Run arbitrary SQL |

`--table` accepts `dataset.table` (uses `--project`, or `BQ_DEFAULT_PROJECT` env var,
or your ADC default project — same resolution order everywhere) or
`project.dataset.table` (that project, ignoring the others).

### Sandbox note

`bq`/`gcloud`/ADC write to `~/.config/gcloud` (token cache, logs). That path isn't
in the Bash sandbox's write allowlist, so these commands need
`dangerouslyDisableSandbox: true` — this is expected every time, not a real error;
don't spend time debugging it, just disable the sandbox for `bq_tool.py` calls the
same way you would for any other command that touches `~/.config/gcloud`.

## How to explore

Default to the cheapest tool that answers the question:

1. **What's in the project?** `list-datasets` / `list-tables` / `dataset-info` — free, metadata only.
2. **What does this table look like?** `schema` first, always — it's free and tells you row/byte counts plus partitioning. Read the `exploration_hint` it returns before writing any query against a large table: it tells you which column to filter on and whether clustering makes certain filters cheap.
3. **What's actually in the rows?** `sample` for a statistical look (especially on large or JSON-heavy tables — it defaults to scanning only recent partitions via `--partition-scope auto`, so you don't accidentally scan years of history just to see a few rows). Use `preview` instead only when you specifically need the first N rows in storage order, or the table doesn't support `TABLESAMPLE` (some views don't).
4. **Don't know the table name?** `search --keyword X` before guessing — cheaper than scanning `list-tables` across every dataset.
5. **Running a real query?** `query --dry-run` first on anything that isn't obviously tiny or narrowly filtered, so you (and the user) see the byte/cost estimate before it runs for real. This is the same courtesy the old MCP server's usage-summary footer gave for free — it's now on you to actually invoke `--dry-run`, so do it rather than skipping straight to execution on a table you haven't checked the size of.

## The destructive-statement guard

`query` refuses to execute `DELETE`, `UPDATE`, `DROP`, `TRUNCATE`, `ALTER`, `MERGE`,
`CALL`, `INSERT`, or `CREATE OR REPLACE` unless `--confirm-destructive` is passed.
This is deliberately **not** a blanket ban like the old server's — the user wants
these statements available for real workflows, just never run on their say-so
alone.

**Never pass `--confirm-destructive` unless the user has explicitly approved that
exact SQL statement in the current conversation.** Concretely, before running
anything destructive:

1. Show the user the exact SQL you're about to run.
2. Run `query --dry-run` on it first and show them the bytes/estimated cost and
   (from `destructive_statement_detected` in the output) confirm it's flagged as
   destructive — so they're approving with full information, not a guess.
3. Wait for their explicit go-ahead on *that statement* — a prior "yes, do the
   plan" for a task that didn't show them this SQL doesn't count, and approval for
   one destructive statement doesn't carry over to a different one later in the
   same task.
4. Only then re-run with `--confirm-destructive`.

If a task seems to call for a destructive statement and you're not sure the user
has actually seen it yet, stop and ask rather than assuming.

## Notes

- `BQ_DEFAULT_PROJECT` (if set in your shell) still works as the default-project
  fallback, same env var name the old server used.
- `BQ_ESTIMATED_QUERY_PRICE_PER_TIB_USD` (default `6.25`) controls the cost
  estimate in `usage`; set it to `0` to omit cost fields entirely.
- Costs are on-demand list-price estimates — reservations, editions, and discounts
  aren't reflected.
