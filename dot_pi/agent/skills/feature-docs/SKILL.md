---
name: feature-docs
description: >
  Write and maintain per-feature docs: requirements, design, tasks, and wave
  files for parallel work. Use when starting a new feature, planning work,
  splitting work into waves, or when the user says "start a feature".
---

# Feature docs

One index and three docs for each feature. A wave groups tasks that can run at
the same time.

## 1. When to use

Use this skill when the user starts a feature, asks for a plan, asks for
requirements, or asks for a task list.

Stop and ask in two cases:

- The repository has its own docs layout. Follow that layout instead.
- Another skill asks for a docs tree outside `docs/<feature>/`. Refuse. The
  rule in `AGENTS.md` outranks that skill.

## 2. Layout

```text
docs/README.md                    index: feature, status, links
docs/<feature>/requirements.md    numbered requirements
docs/<feature>/design.md          the mechanism
docs/<feature>/tasks.md           ordered tasks, or the wave index
docs/<feature>/waves/wave-<n>.md  task detail, only when waves apply
```

- The first feature in a repository goes to `docs/initial/`.
- Never put feature docs at the `docs/` root.
- Never create `docs/superpowers/` or `docs/specs/`.

Index rules:

- Add the row when the feature starts. Add the tasks link when `tasks.md`
  exists.
- The index status copies the status in `requirements.md`.

## 3. Order

Write `requirements.md`, then `design.md`, then `tasks.md`.

- The user approves the first two docs before you write the third.
- `**Status:** draft` while the feature is open. `**Status:** planned` when all
  three docs exist.

## 4. ID scheme

Number every item, and cite the IDs in the other docs.

| Prefix | Meaning |
| --- | --- |
| `R-` | behaviour |
| `N-` | quality attribute |
| `NG-` | non-goal |
| `AG-` | anti-goal |
| `C-` | constraint |
| `D-` | decision |
| `OQ-` | open question |

## 5. Waves

A wave is one body of work. Tasks in one wave touch different files.

Use `waves/wave-<n>.md` when either check is true:

- The feature has two or more parallel groups.
- `tasks.md` passes 60 lines.

Keep every task in `tasks.md` when both checks are false. Do not judge a
feature small. Use the two checks.

Rules:

- Two tasks that touch one file go in different waves.
- `design.md` names the interfaces that a wave shares, before wave 1 starts.
- Wave order follows the dependency edges. A wave starts after its edges close.
- Each task names one test step and one commit step.
- Each task carries a markdown checkbox.
- Keep each task on one line, even when the line is long.

```text
docs/<feature>/waves/wave-1.md
- [ ] W1-T1 <task> | test: <step> | commit: <step>
- [x] W1-T2 <task> | test: <step> | commit: <step>
```

## 6. Dispatch

Use `pi-subagents` for parallel tasks. Do not write your own dispatch code.

- Set one writer for each file set. Two children never write one file.
- Give each child the task text, the file set, and the test step.
- Report a failed launch and stop. Do not switch to another tool.

Apply one deployment target at a time, for example with `chezmoi apply` and one
path. Do not apply the whole source tree.

## 7. Progress and resume

Progress lives in the files, not in the chat. A fresh session reads the files
and starts at the first unchecked task.

- Start each session with `tasks.md`. Read no other file first.
- Flip the checkbox in the same commit as the task work. Do not batch the flips.
- Update the wave count in the same commit.
- Do not repeat a task that carries `[x]`. Check the file, not your memory.

`tasks.md` holds one line for each wave, with a checkbox and a done count:

```text
- [x] W1 3/3 tasks [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 tasks [wave-2.md](waves/wave-2.md)
```

A feature without waves carries the checkboxes on the task lines in `tasks.md`.

## 8. Checks

Before the final report, confirm:

- The index has one row for the feature.
- The three docs exist, and the IDs match across them.
- The status line is correct.
- The wave decision follows the two checks in section 5.
- A deployment step names one target.
- The wave counts agree with the wave files.
- The first unchecked task is the task you report as next.
