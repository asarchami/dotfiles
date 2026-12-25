---
name: codescan
description: >
  Run cost-effective code quality audits and refactors with the `codescan` CLI.
  Use when the user asks to scan code quality, audit a repo or diff, find code
  smells or complexity hotspots, or plan and apply refactors with `codescan`.
---

# Codescan

Keep code quality audits and refactors cheap by letting the `codescan` CLI do
static analysis first (0 LLM tokens), fanning out only flagged files to light
models with structured output, and verifying every refactor against tests and
a follow-up scan.

## 1. Run static analysis first (0 LLM tokens)

Run `codescan` in the shell before reading files with the LLM:

- **Diff / current work**: `codescan scan --diff --diff-ref HEAD --format json`
  (add `--secrets` when checking for leaked credentials).
- **Directory / whole repo**: `codescan scan [path] --format json` (or
  `--format table` for a quick overview).
- **Symbol & impact lookups** (uses the running daemon over plain HTTP, with
  no MCP server overhead):
  - `codescan tool --list`
  - `codescan tool <name> --schema`
  - `codescan tool <name> --json '{...}'` (e.g. `find_symbol`, `get_impact`,
    `search`).

Do not ask an LLM to audit files that `codescan scan` did not flag unless the
user explicitly asks for a manual review.

## 2. Inspect flagged targets cheaply

Group the JSON findings by file or module, then pick the lightest execution
path:

- **1–2 small flagged files**: read and triage them inline; skip subagent
  cold-start overhead.
- **3+ flagged files or modules**: fan out with `run_workflow` using
  `parallel(targets, ...)` (read the `run-workflow` skill if needed):
  - Set `model="flash"` (or `"flash_lite"` for simple mechanical smell checks).
  - Pass only the target path and its relevant `codescan` findings in each
    prompt.
  - Enforce a compact JSON `schema` (for example: `file`, `line`, `severity`,
    `issue`, `refactor`, `risk`) so workers return structured rows instead of
    prose.
  - Wrap the fan-out in `with_budget(max_tokens=..., max_agents=..., max_seconds=...)`
    and log `tokens_used(scope)` as a hard cost cap.

## 3. Triage and refactor

Review the aggregated findings in the parent session, drop false positives, and
rank by impact and risk.

- **Small, isolated refactors** (1–3 disjoint files, no behaviour change):
  - Apply inline or via parallel `invoke_subagent(..., TypeName="self", Model="flash", Workspace="inherit")`
    workers (one writer per file).
  - Escalate to `Model: "inherit"` (or `"pro"`) only on retry or tricky logic.
  - Reuse a worker via `send_message` for follow-up fixes instead of spawning a
    fresh one.
- **Large structural refactors** (shared interfaces, cross-cutting changes, or
  more than a few files):
  - Hand the triaged findings into `feature-docs` and then `feature-implement`
    instead of refactoring ad hoc.

## 4. Verify and report

Before reporting done:

1. Read `git diff` for every modified file.
2. Run the project's test suite and check its exit status.
3. Re-run `codescan scan --diff --format table` (or compare against a
   `--baseline` / `--fail-on-score-drop`) to prove quality improved and no new
   findings were introduced.
4. Report commands and outputs (score/findings before and after, tests run,
   and `tokens_used` if `run_workflow` ran), following `AGENTS.md`.
