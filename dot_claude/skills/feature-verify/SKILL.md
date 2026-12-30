---
name: feature-verify
description: >
  Independently verify a completed feature branch against its docs/<feature>/
  spec, project rules, and test gate before merge. Outputs PASS or adds
  follow-up tasks/waves to docs/<feature>/ for feature-implement to resolve.
  Use when the user says "verify", "confirm the implementation", "audit the
  branch", "review the implementer's work", or "check if it's ready to merge".
---

# Feature verify

Verify a `feat/<feature>` branch built by another agent or session before it
merges. Read diffs, run the gate, and return a verdict. Never edit source or
test code unless the user asks you to fix findings. On `CHANGES REQUESTED` or
`BLOCKED`, write the follow-up tasks or wave into `docs/<feature>/` (and update
`docs/README.md`) so `feature-implement` can pick them up.

Never trust checkboxes, commit messages, or an implementer's summary. Every
claim needs evidence from this session: read the code and run the commands.

## 1. Start and scope check

1. Read `CLAUDE.md` (if present) and identify the feature branch:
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
  one `AskUserQuestion` call (up to 4 rows at a time), what to do with each row.
  The options are: fix it now (becomes a Fix List item), accept it (delete the
  row and record the acceptance in the report), or move it to a follow-up
  feature (delete the row and name the feature in the report). A row with
  `Blocks done` set to yes cannot be accepted.

## 2. Secrets scan

Read `git diff <base>..HEAD` for secrets: `sk-`, `ghp_`, `AKIA`, private keys,
tokens, hardcoded personal paths or emails. Any hit is an immediate **BLOCK**.

## 3. Requirement, decision, and diff audit

Read `git diff <base>..HEAD`. On a large diff, delegate parallel read-only
`Explore` agents per module. Verify:

1. **Every `R-*`, `N-*`, `C-*`, and `D-*`** in `requirements.md` and
   `design.md` has a real implementation in the diff, not a stub, TODO, or dead
   code.
2. **Every `AG-*` (anti-goal)** is actively prevented, not violated by an edge
   case.
3. **Every row in `Decisions made during implementation`** (in wave files or
   `tasks.md`) is sound: the implementer did not silently drop a requirement or
   weaken a constraint.
4. **Tests are real**: new tests exercise the requirements and edge cases, and
   no existing test assertion was weakened, skipped, or deleted to make the
   build green.
5. **Project rules**: check every rule in `CLAUDE.md`.

## 4. Run the verification gate yourself

Run the project's full test, lint, format, type-check, and dependency/audit
commands in this session. Check exit codes directly: redirect output to a file
and read `$?`, never the end of a pipe. Examples:

- **Go**: `go test -race ./...`, `go vet ./...`.
- **Python**: `uv run pytest`, `uv run ruff check`, the type checker.
- **Rust**: `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo fmt --all -- --check`.

Static analysis is part of the gate; never skip it. Also run any `test:` command
from `tasks.md` / `waves/wave-*.md` that the workspace command does not cover.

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

Output the report in chat. Never write a report file into `docs/` or an
artifact. Use this structure and drop any empty section:

```markdown
## `feature-verify` Verdict: **PASS (ready to merge)** | **CHANGES REQUESTED** | **BLOCKED**

Branch `feat/<feature>` (`<short-sha>`, clean working tree, `<N>` files changed) — <one-line summary>.

### 1. Gate Results

| Check | Result | Details |
| --- | --- | --- |
| Secrets scan | PASS / FAIL | <hits> |
| <test / lint / fmt / type commands> | PASS / FAIL / Sandbox blocked | <exact counts or reason> |

### 2. Traceability & Implementer Decisions Audit

- **`R-*`, `AG-*`, `D-*`** (`file`): <verified behavior> — **PASS / FAIL**.
- **Checklist & status**: <task count, `requirements.md` vs `docs/README.md`, audit of Decisions rows>.

### 3. Fix List (when `CHANGES REQUESTED` or `BLOCKED`)

1. `path/to/file:line` — <what is wrong, citing `R-*` / `AG-*`, and what the fix must prove>.

### 4. Minor Non-Blocking Nits (optional)

1. `path/to/file:line` — <brief note>.

### 5. Open Items

| Item | Source | User's call | Result |
| --- | --- | --- | --- |
| <ID and item> | <wave file or tasks.md> | fix now / accept / follow-up | <Fix List number, or closed> |

### 6. Open Manual Checks

- <human checks not closed by unit tests>.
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
   and re-run the gate before issuing `PASS`.
