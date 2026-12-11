---
name: feature-implement
description: >
  Implement a feature planned with the feature-docs skill: run every task and
  wave in docs/<feature>/ to the end on Sonnet subagents, decide on its own,
  and record each decision in the task or wave file. Use whenever the user
  says "implement", "build it", "start implementing", "run the tasks/waves",
  "continue the feature", or resumes a half-done feature after its docs are
  planned.
---

# Feature implement

Takes a feature whose docs are `planned` (see `feature-docs`) and carries it
to `done` in one run. The files are the source of truth: any session can stop
and resume from them.

## Start

1. Check out `feat/<feature>`. Uncommitted changes: stop and ask, never stash
   or discard.
2. Read `docs/<feature>/requirements.md`, `design.md`, `tasks.md`, and every
   wave file with an unchecked task.
3. Status not `planned`: stop and tell the user the docs aren't approved.
4. Start at the first unchecked task. Never redo a task marked `[x]`; trust
   the file over memory.

## Delegate

- Every task that writes code goes to the Agent tool with `model: "sonnet"`,
  whether it sits in a wave or in `tasks.md`. Delegate as much as possible.
- The main session keeps orchestration, diff review, integration and wiring
  tasks, and commits.
- Parallel waves: follow the `parallel-agent-waves` skill. Launch all tasks of
  a wave in one message. One writer per file set; two agents never write one
  file.
- Each agent gets its whole task block plus the design sections it cites, the
  test command as its success signal, and an anti-gaming rule: make the test
  pass by doing the task, never by weakening the test.
- Agents don't commit. Parallel commits on one branch collide.

## Verify and commit

For each finished task:

1. Read the agent's diff. A self-reported pass is not evidence.
2. Run the task's test command yourself and check its exit status, not the
   tail of a pipe.
3. Commit the task with the `commit-message` skill. Flip its checkbox and the
   wave count in `tasks.md` in the same commit.

## Decide, don't ask

Make the call you can defend in review and keep going. Record every decision
that departs from or fills a gap in the docs under a **Decisions made during
implementation** section at the end of the task's wave file (or `tasks.md`
when there are no waves):

```text
| Task | Decision | Why |
| --- | --- | --- |
| W2-T3 | Kept the old flag as an alias | Scripts in ci/ still pass it |
```

Changing a requirement or design decision: update `requirements.md` or
`design.md` too, and cite the change in the table.

Stop and ask only for choices that are hard to undo: data formats, public
APIs, migrations, deletes, security or privacy. Finish every task that
doesn't depend on the answer first, then ask all open questions together.

## Finish everything

- Run every wave to the end. Don't stop between waves to report.
- A task whose test still fails after two fix attempts: mark it `[!]`, add a
  `- Blocked:` sub-bullet with the failing command and why, and continue with
  every task that doesn't depend on it.
- When all tasks are `[x]`, set status `done` in `requirements.md` and the
  `docs/README.md` index, in one commit.

## Report

Tell the user briefly:

- tasks done vs total, and any blocked tasks with their reason
- how many decisions were recorded, and where
- open questions that need them
