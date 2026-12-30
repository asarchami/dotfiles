---
name: docs-migrate
description: >
  Move a project whose docs predate the feature-docs standard onto that
  standard: one docs/README.md index, docs/<feature>/requirements.md,
  design.md, tasks.md, and waves/wave-<n>.md where waves apply. Use when the
  user asks to refactor, migrate, update, or restructure existing docs, or
  says the docs are in an older format, grew one feature at a time, or predate
  the current standard. Not for a new feature: the feature-docs skill does
  that.
---

# Docs migrate

Each project accumulates docs in its own shape: capital file names, a root
`DESIGN.md` that holds everything, per-phase design files, plain tickets. This
skill moves that material onto the `feature-docs` format.

The format lives in the `feature-docs` skill. Read that skill and its
`references/templates.md` before you write a file. Do not copy the format here.
Two templates then drift apart.

## Two invariants

A migration rewrites and deletes, so two rules hold it honest.

1. **No silent loss.** Every old file appears in the coverage table. It maps to
   a new file, folds into a new file, or is deleted with a reason.
2. **Citations still resolve.** Every reference to a moved path or to a
   `§N`/`Task N` number gets an update or a recorded decision.

Old prose is history. You may merge, condense, and rewrite it. You may not
lose a fact that a reader still needs, and you may not break a link.

## 1. Invent the tree

Read the whole `docs/` tree first. Read every top-level doc, then the code that
cites a doc path. A tree written by another skill (`docs/superpowers/`,
`docs/specs/`, `docs/plans/`) counts as old docs: each file in it moves into
a `docs/<feature>/` directory. Feature docs never stay outside that layout.

The repo may already hold a migration plan: a planned or draft feature that
describes this reorg, with a mapping table and waves. Read it, and keep its
rows. Re-derive a row only when it breaks a fact. The plan then becomes the
work list, and the `feature-implement` skill runs it.

Write these facts down:

| Fact | Example |
| --- | --- |
| Old file | `docs/features/alpha/TICKETS.md` |
| What it holds | two checked tickets, one open |
| Proposed home | `docs/alpha/tasks.md` |
| Action | move, merge, split, delete |
| Cites | `src/app.py` comment, `README.md` link |

Find the citations by search, not by memory:

```bash
rg -n 'docs/[A-Za-z0-9_./-]+\.md' --glob '!docs/**'
rg -n '§[0-9]+|Task [0-9]+|section [0-9]' --glob '!node_modules'
```

## 2. Stop once, for the mapping table

Put the inventory in the reply as one table: old path, new path, action. The
user then approves, edits, or refuses rows. This is the only planned stop.

Answer each question from the old docs, the code, and best practice first. Ask
with `ask_question` only when none of them settles it and a wrong guess is
costly to undo: two old files claim one new name, or a doc has no obvious
home. Never ask to confirm an obvious choice. Decide the rest, mark the row,
and record it in **Decisions made for you**.

## 3. Move

- Name the branch after the work. A planned feature that describes the
  migration gives `feat/<feature>`. A migration with no plan gives `docs/migrate`.
  Create it before the first commit. Never commit on the default branch.
- Branch from the default branch after a pull. Already on another branch: keep
  it and say so. Dirty tree: stop and ask. Never stash or discard.
- Resume on the same branch.
- Use `git mv` when a file survives as a whole file. `git log --follow` then
  finds it.
- Use `git rm` when content folds into another file. The history list in the
  target names the old path.
- Lower-case every file name. `REQUIREMENTS.md` and `requirements.md` are two
  files on Linux and one on macOS. Rename before you merge.
- The `docs/` root holds `README.md` only.
- Leave `README.md`, `AGENTS.md`, `GEMINI.md`, and `CLAUDE.md` at the project root. Fix their doc links,
  and change nothing else in them.

## 4. Fill each section from a source

Map each old section to a section the template asks for. Each template section
takes one of three fills:

1. the old content, moved under the new heading
2. the line `No source in the old docs` and a decision ID
3. a new row in **Decisions made for you**

Every choice you make for the user goes in the **Decisions made for you** table
in `requirements.md`: the question, your choice, the alternative you rejected,
a one-line why. It is the user's audit trail, so leave no choice out of it.

An **open item** is work or a fact the old docs leave unresolved that only the
user can close: deferred work, a known gap, a risk left unfixed. Give each an
`O-` row in the **Open items** table in `requirements.md`. `feature-implement`
and `feature-verify` refuse to run while that table has rows, so add a row only
when the user must act. Settle everything else yourself.

A file, a function, a type, a column, or a test that no source names is a new
fact. Write it as a decision row with an ID, and mark it proposed in the
design. Leave it out when it does not earn a decision.

Old tasks become task blocks. The first line is the one-line task line
(`- [ ] <id> <task> | files: <paths> | test: <command> | commit: <subject>`).
Indented sub-bullets (`Why`, `Context`, `Steps`, `Done when`, `Watch`) carry
the detail the old ticket held. A sub-bullet with no source is left out, not
guessed. A `test` command that no old doc names is a decision row, and the
task line says `test: TBD` until the user confirms it. A checked old ticket
stays `[x]`.

Every task's `Why:` line cites at least one `R-` or `N-`, and every `R-` and
`N-` in `requirements.md` appears in some task's `Why:` line. Take the link from
the old ticket when it names a requirement. A ticket that names none and holds
behaviour gets a new `R-` row, marked proposed with a decision row. A
requirement with no old task gets a task: `[x]` when the code already does it
(name the file in `files:`), `[ ]` otherwise.

Write the wave index lines in `tasks.md` in the format `feature-implement`
updates:

```text
- [x] W1 3/3 [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 [wave-2.md](waves/wave-2.md)
```

Old prose is history. Join, cut, and reorder it when that helps a new session.
Add a **History** list at the end of the new doc:

```text
## History

- `docs/features/alpha/TICKETS.md` (tickets, merged here)
- `docs/PLAN.md` §2 (task list, merged here)
- `docs/deprecated/old-notes.md` (sketch, dropped: superseded by §4.2)
```

A dropped file gets a line. A dropped file with no line is a silent loss.

Number the items again when the old IDs collide across features. Old IDs stay
when they still read clean, so a citation from code keeps its meaning. Say
which choice you made.

## 5. Do not invent

A migration copies facts. The old docs and the code hold those facts. When a
fact is missing, take fill 2 or 3 from section 4, or an **Open items** row when
only the user can supply it. Never write a guess as a
fact. A guessed column, file, or exit code outlives the guess and misleads the
next session.

## 6. Status for old features

The status carries the `feature-docs` meaning and nothing else. `planned` means
the three docs exist. `done` means every task carries `[x]`. Most old features
land on `planned`, because their tasks stay open. Copy that value into the
index row. A feature whose **Open items** table has rows cannot run
`feature-implement`, so tell the user to close them first.

## 7. Order of work

1. Rename the files. No content change yet. Commit.
2. Merge and rewrite one feature directory per commit. A wave runs in
   parallel when two directories do not share a file.
3. Write `docs/README.md` last. It names final paths, so it waits for every
   move.
4. Fix citations in code, scripts, and root files. Commit once per group.

Run `feature-implement` on the open tasks in a fresh session, so it does not
carry the migration chat history.

All tasks in one commit loses the review. One commit per directory keeps it.

## 8. Verify

Run each command and show the output.

```bash
git branch --show-current                # the migration branch, not the default
ls docs                                  # README.md and feature directories only
find docs -maxdepth 1 -type f            # only README.md
find docs -mindepth 2 -name '*[A-Z]*.md' # prints nothing
git log --follow --oneline -- docs/<feature>/design.md
rg -n 'docs/features/|docs/DESIGN\.md|docs/REQUIREMENTS\.md|docs/PLAN\.md'
```

The follow output holds the rename and the commits before it. One line only
means the file moved without its history. Use `git mv` and repeat.

The last search prints only History lines. Any other hit is a broken citation.

Then check:

- Every coverage row has a landed path or a reason.
- Every `docs/<feature>/` holds `requirements.md`.
- Every index row matches a status line.
- Every `R-` and `N-` is cited by a task, and every task cites one. This prints
  nothing, run in each `docs/<feature>/`:
  `for id in $(grep -oE '\b[RN]-[0-9]+' requirements.md | sort -u); do grep -rqE "Why:.*\b$id\b" tasks.md waves 2>/dev/null || echo "uncovered $id"; done`
- Every open item you report has a row in **Open items**.
- Each task line is on one line and carries a test command, or `TBD` with a
  decision row.
- Every `docs/<feature>/` with waves holds index lines in the format above.

## 9. Report

Tell the user:

- files moved, merged, dropped, with the counts
- citations you changed, and any citation you left and why
- the commits, one line each
- the material you dropped, so the user can veto it

Do not claim the docs are clean without the command output.
