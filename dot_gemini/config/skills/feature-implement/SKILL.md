---
name: feature-implement
description: >
  Implement a planned feature to the end in one run with no questions to the
  user, except that it refuses to start while planning open items remain. Run
  every task and wave in docs/<feature>/ with subagents, decide each open
  question by best judgment, and record each decision and each open item in the
  wave file or tasks.md. Use when the user says "implement", "build it", "start
  implementing", "run the tasks", "run the waves", "continue the feature", or
  resumes a feature whose docs are planned.
---

# Feature implement

Run every task and wave of a `planned` feature to `done` in one run. The user
answers no questions during the run, with one gate: the run does not start
while `requirements.md` holds open items from planning (step 1.4). The files
are the source of truth, so any session can resume from them.

The format belongs to the `feature-docs` skill. The task block, the wave index,
and the status line come from there. Read that skill before the first task.

## 1. Start

1. Read `AGENTS.md`, then switch to `feat/<feature>`. The `feature-docs` skill
   names that branch. This skill never creates one.
2. Read `requirements.md`, `design.md`, `tasks.md`, and every wave file.
3. The status is not `planned`: stop. The user did not approve the docs.
4. `requirements.md` holds a row in **Open items**: stop before the first task.
   Planning left work that only the user can close. List each row (ID, item,
   needs) in one reply and ask the user to close all of them. A row is closed
   when the user has settled it and you have deleted it from the table, with a
   `Q-` row in `requirements.md` where the answer shapes the work. Start only
   when the table is empty or gone. Open items that `feature-implement` wrote
   in a wave file or `tasks.md` do not block a resume.
5. The user names no feature, and two or more features are `planned`: ask which
   one. This and step 4 are the only questions.
6. Resume at the first unchecked task. Check the file, not your memory.
7. The tree is dirty: keep the work, add it to the task's commit, and note it in
   the report. Never stash or discard.
8. Record the base commit for the final quality scan: `git rev-parse HEAD`.

## 2. Delegate

- Delegate each task that writes code to a subagent using `invoke_subagent`
  with `TypeName: "self"`, `Model: "flash"`, and `Workspace: "inherit"`.
  - Tell each child to read the `codescan` skill when it is available. Tell the
    child to use `codescan tool` (`find_symbol`, `get_impact`, `get_callers`)
    before edits to find callers and duplicate code.
  - Default to `Model: "flash"` for well-specified tasks.
  - Escalate to `Model: "inherit"` (or `"pro"`) only for cross-cutting or
    architecturally tricky tasks, or on attempt 2 after a failed `test:`.
  - If a task is a tiny single-file edit with nothing to parallelize, do it
    inline instead of paying subagent cold-start overhead.
  - If a finished child fails verification and needs a follow-up fix, message
    that same subagent via `send_message` to keep its context warm instead of
    spawning a new one.
  - For a wave with multiple independent tasks, invoke them in parallel in one
    turn (or use `run_workflow` with `model="flash"` and `with_budget(...)`
    for large multi-wave fan-outs).
- One writer for each `files:` set. Two children never write one file.
- A wave: launch every task in parallel in one turn, in `files:` order.
- Flat `tasks.md`: launch the tasks that touch different files in parallel, in
  the order of the file.
- Give each child its task block and the design sections it cites. The `test:`
  command is the success signal. Tell the child: make the test pass by doing the
  task, never by weakening the test.
- Children do not commit.
- A launch fails: do the task yourself, and note it in the report.

## 3. Verify and commit

For each finished task:

1. Read the diff. A child's pass is a claim, not proof.
2. Run the `test:` command yourself. Check the exit status, not the end of a
   pipe.
3. Run `codescan scan --diff --diff-ref HEAD --format json`. Inspect the new
   findings in the files the task names.
4. Fix each new finding in the task scope before the commit. Record an
   out-of-scope finding in the Decisions table.
5. Commit with the task line's `commit:` subject (using Conventional Commits
   format, e.g. `type(scope): subject`). End the message with a trailer
   `Task: <feature>/<task-id>`, after a blank line: `Task: auth/W2-T3`. The
   header stays a plain conventional commit, so commitlint passes. The task id
   is the one on the task line (`W2-T3` in a wave, `T3` in a flat `tasks.md`).
   Trace with `git log --name-only --grep '^Task: <feature>/<task-id>$'` for a
   task's files, `git log --grep '^Task: <feature>/'` for the feature, and
   `git log --format='%h %(trailers:key=Task,valueonly) %s' -- <path>` for the
   task behind each change to a file.
6. Flip the checkbox and the wave count in the same commit.
7. Commit the files the task names, and no others. Build output, caches, and
   editor files stay out.
8. One task, one commit, and the `Task:` trailer appears on no other commit. A
   task whose checkbox is `[x]` has a commit with its trailer: check with
   `git log --grep '^Task: '` before you move on. Docs-only commits of the run
   (the final `done` status) carry no trailer.

## 4. Decide, never ask

You hold the user's authority for this run. Answer each question yourself.

- Choose the option that is easiest to reverse.
- Follow `design.md`, then `requirements.md`, then the code as it stands.
- Record every decision in the **Decisions made during implementation** table
  at the end of the wave file, or of `tasks.md` when there are no waves.
- A decision that changes a requirement or a design: update that doc in the
  same commit and cite the change in the table.
- A task needs a delete, a public interface change, or a data migration: choose
  the narrowest safe version and record it with its risk.
- The design leaves a fact open: pick one, mark it proposed, give it a row.
- Never wait for an answer. The report carries the decisions.

```text
| Task | Decision | Why |
| --- | --- | --- |
| W2-T3 | Kept the old flag as an alias | Scripts in ci/ still pass it |
```

Record an **open item** for anything a decision cannot close: work deferred, a
known gap, a risk left unfixed, a step only the user can do. Use the **Open
items** table beside the decisions. Leave nothing only in the report.

```text
| ID | Item | Needs | Blocks done |
| --- | --- | --- | --- |
| W2-O1 | `/__comment` routes lack the origin guard | A follow-up feature | no |
```

## 5. Finish

- Run every wave to the end. Do not report between waves.
- A task's test still fails after two fix attempts: mark the task `[!]`. Add a
  `- Blocked:` sub-bullet with the command and the reason. Continue with each
  task that does not depend on it.
- Every task carries `[x]`: set the status to `done` in `requirements.md` and in
  the `docs/README.md` index, in one commit.
- A task carries `[!]`, or an open item has `Blocks done` set to yes: the status
  stays `planned`, and each dependent decision gets a row.
- After the last task, run `codescan scan --diff --diff-ref <base> --format json`
  against the base commit from Start. Fix each finding, or record it in the
  Decisions table.

## 6. Report

Follow the Evidence rules in `AGENTS.md`. Give the command and its output for
each state.

- tasks done of the total, and each blocked task with its reason
- the number of decisions and of open items, and the file that holds the tables
- the branch, the status, and the index row
- the codescan scan result and each finding you recorded
- each dirty-tree file you committed, if any
