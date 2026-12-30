---
name: feature-verify
description: >
  Independently verify a completed feature branch against its docs/<feature>/
  spec, project rules, test gate, and codescan quality/secrets checks before
  merge. Outputs PASS or adds follow-up tasks/waves to docs/<feature>/ for
  feature-implement to resolve. Use when the user says "verify", "confirm the
  implementation", "audit the branch", "review the implementer's work", or
  "check if it's ready to merge".
---

# Feature verify

Verify a `feat/<feature>` branch built by another agent or session before it
merges. Read diffs, run tests and `codescan`, and return a verdict. Never edit
source or test code unless the user asks you to fix findings. On
`CHANGES REQUESTED` or `BLOCKED`, write the follow-up tasks or wave into
`docs/<feature>/` (and update `docs/README.md`) so `feature-implement` can pick
them up.

Never trust checkboxes, commit messages, or an implementer's summary. Every
claim needs evidence from this session: read the code and run the commands.

## 1. Start and scope check

1. Read `AGENTS.md` (if present) and identify the feature branch:
   `git branch --show-current` and `git status --short`.
2. Determine the base branch (usually `main`) and inspect what changed:
   - `git log <base>..HEAD --oneline`
   - `git diff --stat <base>..HEAD`
3. Read `docs/<feature>/requirements.md`, `design.md`, `tasks.md`, every
   `waves/wave-*.md`, and `docs/README.md`.
4. Check scope hygiene:
   - Only files named in task `files:` blocks (plus `docs/<feature>/` and
     `docs/README.md`) were modified. Flag unexpected or unrelated files.
   - No other `docs/<other>/` folder was edited and no other feature checkbox
     was flipped.
   - The working tree is clean (no untracked build artifacts or leftover temp
     files).

### Open items gate

Open items come from two places. Read both tables before the audit.

- **From planning**: rows in **Open items** in `requirements.md`. Stop. The
  feature was never ready to implement. List each row (ID, item, needs) and ask
  the user to close all of them. Do not audit or run the gate until the table is
  empty or gone. A row is closed when the user has settled it and the row is
  deleted, with a `Q-` row where the answer shapes the work.
- **From implementation**: rows in **Open items** in a wave file or `tasks.md`.
  Do not stop. Make addressing them part of this verification: ask the user, in
  one `ask_user` call (up to 4 rows at a time), what to do with each row.
  The options are: fix it now (becomes a Fix List item), accept it (delete the
  row and record the acceptance in the report), or move it to a follow-up
  feature (delete the row and name the feature in the report). A row with
  `Blocks done` set to yes cannot be accepted.

## 2. Static quality and secrets scan (`codescan`)

Run static analysis first (0 LLM tokens) before deep-reading code:

1. **Diff, secrets, and suppressions scan** (one scan analyzes the whole tree
   and tags every finding with `change: new|fixed|unchanged|moved` and
   `touched`):
   `codescan scan --diff --diff-ref <base> --secrets --secrets-block --strict-suppressions --format json`
2. **Score / baseline gate**:
   - If `.codescan/baseline.json` exists:
     `codescan scan --baseline .codescan/baseline.json --fail-on-new --fail-on-score-drop 0.5 --format table`
   - Otherwise:
     `codescan scan --format table --threshold 90`
3. **Check for**:
   - Any secret hit (`--secrets-block` exit 1, plus manual diff scan for `sk-`,
     `ghp_`, `AKIA`, hardcoded personal paths/emails) → immediate **BLOCK**.
   - Any `change == "new"` or high-tier finding on touched files, complexity
     spike, duplication, long function, or documentation coverage drop.
   - Any edit to `.codescan/suppressions.json` or `.codescan-secrets-allow` in
     the diff — require an explicit, valid justification (never let an
     implementer silence a new smell or secret silently).
   - Expired or unused suppressions (`--strict-suppressions` exit 2).
4. **Blast-radius check (when daemon-indexed: Go/TS/JS/Python/Ruby)**:
   - Use `codescan tool get_impact` / `explore_symbol` on modified public
     symbols and `codescan tool get_affected_tests` on changed files to confirm
     callers and reachable tests were checked without reading whole files.

## 3. Requirement, decision, and diff audit

Read `git diff <base>..HEAD` and verify the items below. On a large diff,
delegate parallel read-only `scout` subagents per crate or module to
`pi-subagents`. The `pi-subagents` skill holds the call shape.

1. **Every `R-*`, `N-*`, `C-*`, and `D-*`** in `requirements.md` and
   `design.md` has a real implementation in the diff — not a stub, TODO, or
   dead code.
2. **Every `AG-*` (anti-goal)** is actively prevented, not violated by an edge
   case.
3. **Every row in `Decisions made during implementation`** (in wave files or
   `tasks.md`) is sound: confirm the implementer did not silently drop a
   requirement, weaken a constraint, or punt an in-scope `codescan` finding.
4. **Tests are real**: confirm new tests actually exercise the requirements and
   edge cases, and no existing test assertion was weakened, skipped, or deleted
   to make the build green.
5. **Project rules**: check every rule in `AGENTS.md` (for example, mouse
   parity: pointer path, hover state, context-menu row, pointer test, and
   `Mouse support` design section).

## 4. Run the verification gate yourself

Run the project's full test, lint, format, and dependency/audit commands in
this session and check exit codes directly (never behind a pipe that hides
status). Examples:

- **Rust**: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo fmt --all -- --check`, `cargo deny check` (if `deny.toml` exists).
- **Go**: `go test -race ./...`, `go vet ./...`.
- **Python**: `uv run pytest`, `uv run ruff check`, type checker.

Also run any specific `test:` command from `tasks.md` / `waves/wave-*.md` that
is not covered by the workspace command.

## 5. Checklist and status consistency

1. Every task in `tasks.md` and `waves/wave-*.md` is `[x]` (no `[ ]` or `[!]`),
   and wave counts in `tasks.md` match the actual `[x]` counts in each wave
   file.
2. Status in `docs/<feature>/requirements.md` matches `docs/README.md`.
3. If `tasks.md` or `design.md` lists manual checks, confirm they are clearly
   separated. A unit test never closes a manual check.
4. No **Open items** row is left in `requirements.md`, a wave file, or
   `tasks.md`, except a row the user chose to fix now. A feature with an open
   row never gets `PASS`.
5. Every `R-*` and `N-*` in `requirements.md` appears in the `Why:` line of at
   least one task, and every task's `Why:` cites one. An uncovered requirement
   or a task with no requirement is a Fix List item.

## 6. Verdict and report

Output the report directly in chat (never write a report file into `docs/` or
an artifact). Use this exact structure and drop any empty section:

```markdown
## `feature-verify` Verdict: **PASS (ready to merge)** | **CHANGES REQUESTED** | **BLOCKED**

Branch `feat/<feature>` (`<short-sha>`, clean working tree, `<N>` files changed) — <one-line summary>.

### 1. Gate Results

| Check | Result | Details |
| --- | --- | --- |
| `codescan` diff + secrets + suppressions | PASS / FAIL | <secrets count, new findings summary> |
| `codescan` baseline / threshold | <score / grade> | <threshold or baseline comparison> |
| <test / lint / fmt / deny commands> | PASS / FAIL / Sandbox blocked | <exact pass/fail counts or reason> |

### 2. Traceability & Implementer Decisions Audit

- **`R-*`, `AG-*`, `D-*`** (`file.rs`): <verified behavior> — **PASS / FAIL**.
- **Checklist & status**: <tasks count, `requirements.md` vs `docs/README.md`, audit of Decisions rows>.

### 3. Fix List (when `CHANGES REQUESTED` or `BLOCKED`)

1. `path/to/file:line` — <what is wrong, citing `R-*` / `AG-*` / `codescan` rule, and what the fix must prove>.

### 4. Minor Non-Blocking Nits (optional)

1. `path/to/file:line` — <brief note>.

### 5. Open Items

| Item | Source | User's call | Result |
| --- | --- | --- | --- |
| <ID and item> | <wave file or tasks.md> | fix now / accept / follow-up | <Fix List number, or closed> |

### 6. Open Manual Checks

- <live-window or human checks not closed by unit tests>.
```

## 7. Handoff and re-verification

On **CHANGES REQUESTED** or **BLOCKED**, never edit source or test code. Record
the Fix List in the feature docs so `feature-implement` can run it in a fresh
session:

1. **Waves** (`waves/wave-*.md` exist): create `waves/wave-<n>.md` (next number)
   with `[ ]` task blocks covering every Fix List item, in the task block
   format from `feature-docs`. Add the line
   `- [ ] W<n> 0/<k> [wave-<n>.md](waves/wave-<n>.md)` and update the
   **Progress** total in `tasks.md`.
2. **No waves**: append `[ ]` task blocks for every Fix List item to `tasks.md`
   and update its progress count.
3. Set `**Status:** planned` in `requirements.md` and in the `docs/README.md`
   row.
4. Run the repo's docs check script if there is one (for example
   `./scripts/check-docs.sh`).
5. Report the doc paths and tell the user to run `feature-implement` on
   `<feature>`. After the fixes land, re-run `feature-verify` on the delta
   (`git diff <prev-head>..HEAD`), confirm every prior Fix List item is closed,
   and re-run the `codescan` and test gate before issuing `PASS`.
