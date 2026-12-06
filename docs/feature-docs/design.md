# feature-docs: design

**Status:** planned

Two artifacts hold the system. A short contract in `AGENTS.md` stays on in
every session (D-1). One skill holds the procedure (D-2, N-2). The contract
keeps the rule that stops other skills (R-12, AG-1).

## Contract in AGENTS.md

Replace the `## Project docs` section with this text. The section shrinks from
18 lines to 4 (N-1, AG-3).

```text
## Feature docs

Every feature gets docs. The procedure lives in the `feature-docs` skill.
Always: `docs/README.md` is the index. `docs/<feature>/` holds the docs.
No other docs tree. This rule beats any skill.
```

Line 2 names the skill, so the agent finds the procedure (C-5). Line 4 keeps
the guard that outranks other skills (R-12, AG-1). The contract keeps no ID
scheme, no approval order, and no wave rule. Those move to the skill (D-1).

## Skill file outline

Path: `dot_pi/agent/skills/feature-docs/SKILL.md` (C-2, C-3).

```text
frontmatter: name, description
1. When to use        trigger list, and the stop on an existing layout
2. Layout             index entry, three docs, waves directory
3. Order              requirements -> design -> tasks, with approvals
4. ID scheme          R, N, NG, AG, C, D, OQ
5. Waves              split rules, hard trigger, wave file shape
6. Dispatch           pi-subagents assignment, one writer per file set
7. Checks             what to verify before the final report
```

The description carries the trigger words for automatic firing (R-10, C-5):

```yaml
name: feature-docs
description: >
  Write and maintain per-feature docs: requirements, design, tasks, and wave
  files for parallel work. Use when starting a new feature, planning work,
  splitting work into waves, or when the user says "start a feature".
```

## Layout rules

```text
docs/README.md                    index: feature, status, links
docs/<feature>/requirements.md    numbered requirements
docs/<feature>/design.md          mechanism, one section per decision
docs/<feature>/tasks.md           ordered tasks, or the wave index
docs/<feature>/waves/wave-<n>.md  task detail, only when waves apply
```

A feature with one parallel group keeps every task in `tasks.md` (R-6). A
feature with two or more groups uses `waves/` (R-7). A `tasks.md` past 60 lines
uses `waves/` (R-8). The skill checks the 60-line count and the group count.
These two numbers replace a judgment call, so the agent cannot call a feature
small (D-4).

## Wave rules

- A wave is one body of work. Tasks in one wave touch different files (R-5).
- Two tasks that touch one file go in different waves.
- `design.md` names the shared interfaces before wave 1 starts (R-9).
- Wave order follows the dependency edges. A wave starts after its edges close.
- A wave file holds its tasks. Each task names one test step and one commit step.

```text
docs/<feature>/waves/wave-1.md
- W1-T1 <task> | test: <step> | commit: <step>
- W1-T2 <task> | test: <step> | commit: <step>
```

## Dispatch

The skill names `pi-subagents` and stops (N-4, AG-4). It sets one writer per
file set, so two children never write one file. The skill reports a failed
launch and stops. The skill does not switch to another tool (AG-4).

## Progress tracking

Progress lives in the task files (N-6, R-13). A fresh session reads the files
and resumes (R-15, R-16).

A task line carries a checkbox:

```text
- [ ] W1-T1 <task> | test: <step> | commit: <step>
- [x] W1-T2 <task> | test: <step> | commit: <step>
```

`tasks.md` holds the wave index, with one checkbox and one done count for each
wave (R-14):

```text
- [x] W1 3/3 tasks [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 tasks [wave-2.md](waves/wave-2.md)
```

A feature without waves carries the checkboxes on the task lines in `tasks.md`
(R-17). The agent flips a checkbox in the same commit as the work, so the file
never lags the code (R-16). The agent reads `tasks.md` before any other file in
a new session, and starts at the first unchecked task.

## Migration

1. Add the skill file.
2. Replace the `## Project docs` section in `dot_pi/agent/AGENTS.md`.
3. Add `docs/README.md` and the reference page links (OQ-2, NG-5).
4. Apply the two targets only, with `chezmoi apply` and one path. Do not apply
   the whole source. Confirm each live file.
5. Start a feature in a scratch repository and confirm the docs appear (R-10).

## Checks

- `AGENTS.md` section has four lines or fewer (N-1).
- One skill exists, named `feature-docs` (N-2).
- The live `~/.pi/agent/skills/feature-docs/SKILL.md` matches chezmoi (C-2).
- A scratch feature produces the index line and the three docs (R-1, R-10).
- A two-group feature produces `waves/wave-1.md` (R-7).
- Every task line carries a checkbox, and the wave index counts agree with the
  wave files (R-13, R-14).
