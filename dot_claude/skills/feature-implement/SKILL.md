---
name: feature-implement
description: >
  Implement a planned feature to the end in one run with no questions to the
  user. Run every task and wave in docs/<feature>/ on Sonnet subagents, decide
  each open question by best judgment, and record the decision in the wave file
  or tasks.md. Use when the user says "implement", "build it", "start
  implementing", "run the tasks", "run the waves", "continue the feature", or
  resumes a feature whose docs are planned.
---

# Feature implement

Run every task and wave of a `planned` feature to `done` in one run. The user
answers no questions during the run. The files are the source of truth, so any
session can resume from them.

The format belongs to the `feature-docs` skill. The task block, the wave index,
and the status line come from there. Read that skill before the first task.

## 1. Start

1. Read `CLAUDE.md`, then switch to `feat/<feature>`. The `feature-docs` skill
   names that branch. This skill never creates one.
2. Read `requirements.md`, `design.md`, `tasks.md`, and every wave file.
3. The status is not `planned`: stop. The user did not approve the docs.
4. The user names no feature, and two or more features are `planned`: ask which
   one. This is the only question.
5. Resume at the first unchecked task. Check the file, not your memory.
6. The tree is dirty: keep the work, add it to the task's commit, and note it in
   the report. Never stash or discard.

## 2. Delegate

- Send each task that writes code to the Agent tool with `model: "sonnet"`,
  whether it sits in a wave or in `tasks.md`. Delegate as much as possible.
- The main session keeps orchestration, diff review, integration and wiring
  tasks, and commits.
- A tiny single-file edit with nothing to parallelize: do it inline.
- A finished agent fails verification: message that same agent with
  `SendMessage` so it keeps its context, instead of spawning a new one.
- One writer for each `files:` set. Two agents never write one file.
- A wave: follow the `parallel-agent-waves` skill. Launch every task in one
  message, in `files:` order.
- Flat `tasks.md`: launch the tasks that touch different files together, in the
  order of the file.
- Give each agent its whole task block and the design sections it cites. The
  `test:` command is the success signal. Tell the agent: make the test pass by
  doing the task, never by weakening the test.
- Agents do not commit. Parallel commits on one branch collide.
- A launch fails: do the task yourself, and note it in the report.

## 3. Verify and commit

For each finished task:

1. Read the diff. An agent's pass is a claim, not proof.
2. Run the `test:` command yourself. Check the exit status, not the end of a
   pipe.
3. Commit with the `commit-message` skill, using the task line's `commit:`
   subject.
4. Flip the checkbox and the wave count in the same commit.
5. Commit the files the task names, and no others. Build output, caches, and
   editor files stay out.

## 4. Decide, never ask

You hold the user's authority for this run. Answer each question yourself.

- Choose the option that is easiest to reverse.
- Follow `design.md`, then `requirements.md`, then the code as it stands.
- Record every decision in the **Decisions made during implementation** table at
  the end of the wave file. No waves: at the end of `tasks.md`.
- A decision that changes a requirement or a design: update that doc in the same
  commit, and cite the change in the table.
- A task needs a delete, a public interface change, or a data migration: choose
  the narrowest safe version, and record it with its risk.
- The design leaves a fact open: pick one, mark it proposed, and give it a
  decision row.
- Never wait for an answer. The report carries the decisions.

```text
| Task | Decision | Why |
| --- | --- | --- |
| W2-T3 | Kept the old flag as an alias | Scripts in ci/ still pass it |
```

## 5. Finish

- Run every wave to the end. Do not report between waves.
- A task's test still fails after two fix attempts: mark the task `[!]`. Add a
  `- Blocked:` sub-bullet with the command and the reason. Continue with each
  task that does not depend on it.
- Every task carries `[x]`: set the status to `done` in `requirements.md` and in
  the `docs/README.md` index, in one commit.
- A task carries `[!]`: the status stays `planned`, and each dependent decision
  gets a row.

## 6. Report

Give the command and its output for each state, per the verification rules in
`CLAUDE.md`.

- tasks done of the total, and each blocked task with its reason
- the number of decisions, and the file that holds the table
- the branch, the status, and the index row
- each dirty-tree file you committed, if any

Then tell the user to run `feature-verify` in a fresh session before merging.
