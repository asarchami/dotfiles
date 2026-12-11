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

1. Switch to `feat/<feature>`. The tree has uncommitted changes: stop and ask.
   Do not stash or discard them.
2. Read `docs/<feature>/requirements.md`, `design.md`, `tasks.md`, and each
   wave file with an unchecked task.
3. The status is not `planned`: stop. Tell the user the docs are not approved.
4. Start at the first unchecked task. Do not repeat a task that carries `[x]`.
   Check the file, not your memory.

## 2. Delegate

- Send each task that writes code to `pi-subagents`. Do not write your own
  dispatch code. Use the default subagent model from `subagents.defaultModel`
  in settings. Delegate as much as you can.
- The main session keeps orchestration, diff review, integration and wiring
  tasks, and commits.
- Launch all tasks of one wave at the same time. One writer for each file
  set. Two children never write one file.
- Give each child its whole task block and the design sections it cites. The
  test command is the success signal. Tell the child: make the test pass by
  doing the task, never by weakening the test.
- Children do not commit. Parallel commits on one branch collide.
- A launch fails: report it and stop. Do not switch to another tool.

## 3. Verify and commit

For each finished task:

1. Read the child's diff. A self-reported pass is not proof.
2. Run the task's test command yourself. Check its exit status, not the end
   of a pipe.
3. Commit the task. Flip its checkbox and the wave count in `tasks.md` in the
   same commit.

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

## 6. Report

Tell the user:

- tasks done and the total, and each blocked task with its reason
- how many decisions you recorded, and where
- the open questions that need an answer
