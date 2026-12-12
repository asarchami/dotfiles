---
name: feature-implement
description: >
  Implement a feature that the feature-docs skill planned. Run every task and
  wave in docs/<feature>/ to the end with subagents, make decisions without
  the user, and record each decision in the task or wave file. Use when the
  user says "implement", "build it", "start implementing", "run the tasks" or
  "run the waves", "continue the feature", or resumes a feature after its docs
  are planned.
---

# Feature implement

This skill takes a feature with docs in status `planned` and brings it to
`done` in one run. The files are the source of truth. Any session can stop and
resume from them.

## 1. Start

1. Switch to `feat/<dir>`, where `<dir>` is the `docs/<dir>/` name. Do not
   create a branch. The `feature-docs` skill names it.
2. The tree has uncommitted changes: stop and ask. Do not stash or discard.
3. The branch name and the `docs/<dir>/` name differ: stop and ask.
4. Read `requirements.md`, `design.md`, `tasks.md`, and each wave file with an
   unchecked task.
5. The status is not `planned`: stop. Tell the user the docs are not approved.
6. Start at the first unchecked task. Do not repeat a task that carries `[x]`.
   Check the file, not your memory.

## 2. Delegate

- Send each task that writes code to `pi-subagents`. Do not write your own
  dispatch code. Use the default subagent model from `subagents.defaultModel`.
- The main session keeps orchestration, diff review, integration and wiring
  tasks, and commits.
- Launch all tasks of one wave at the same time. One writer for each `files:`
  set. Two children never write one file.
- Give each child its whole task block and the design sections it cites. The
  `test:` command is the success signal. Tell the child: make the test pass by
  doing the task, never by weakening the test.
- Children do not commit. Parallel commits on one branch collide.
- A launch fails: report it and stop. Do not switch to another tool.

## 3. Verify and commit

For each finished task:

1. Read the child's diff. A child's pass is a claim, not evidence.
2. Run the task's `test:` command yourself. Check its exit status, not the end
   of a pipe.
3. Commit with the task line's `commit:` subject. Flip its checkbox and the
   wave count in `tasks.md` in the same commit.
4. Commit the files the task names, and no others. Build output, caches, and
   editor files stay out of the commit.

## 4. Decide, do not ask

Pick the choice you can defend in review, and continue. Record each decision
that changes the docs or fills a gap in them. Put it in a **Decisions made
during implementation** table at the end of the task's wave file. No waves:
put it at the end of `tasks.md`.

```text
| Task | Decision | Why |
| --- | --- | --- |
| W2-T3 | Kept the old flag as an alias | Scripts in ci/ still pass it |
```

A decision changes a requirement or a design decision: update
`requirements.md` or `design.md` too, and cite the change in the table.

An unclear order is not a design question. Ask about it.

Stop and ask only for choices that are hard to undo: data formats, public
APIs, migrations, deletes, security, or privacy. First finish every task that
does not depend on the answer. Then ask all open questions together.

## 5. Finish everything

- Run every wave to the end. Do not stop between waves to report.
- A task's test still fails after two fix attempts: mark the task `[!]`. Add
  a `- Blocked:` sub-bullet with the failing command and the reason. Continue
  with each task that does not depend on it.
- All tasks carry `[x]`: set the status to `done` in `requirements.md` and in
  the `docs/README.md` index, in one commit.
- A task carries `[!]`: the status stays `planned`. The index row keeps the
  same value.

## 6. Report

Tell the user, with the command and its output for each state:

- tasks done and the total, and each blocked task with its reason
- how many decisions you recorded, and where
- the open questions that need an answer
