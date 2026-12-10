---
name: feature-docs
description: >
  Plan a feature as short docs that a new session can resume:
  docs/<feature>/requirements.md, design.md, tasks.md, and
  waves/wave-<n>.md for parallel work, with an index in docs/README.md. Use
  when the user starts a feature, asks for a plan, spec, requirements, design
  or task list, splits work into waves, or resumes a feature. Also use when
  another skill (brainstorming, writing-plans) is about to write a spec or a
  plan. That output goes in these docs, not in docs/superpowers/ or
  docs/specs/.
---

# Feature docs

Each feature gets one index row and three short docs. The docs have two jobs:

- The user can review the plan in two minutes.
- A new session can resume from the files, with no chat history.

Every rule below serves one of these jobs.

## 1. Layout

```text
docs/README.md                    index: feature | status | links
docs/<feature>/requirements.md    what and why, numbered
docs/<feature>/design.md          how, each decision tied to a requirement
docs/<feature>/tasks.md           ordered tasks, or the wave index
docs/<feature>/waves/wave-<n>.md  task lines, only when waves apply
```

- The first feature in a repository with no `docs/` goes to `docs/initial/`.
- Never put feature docs at the `docs/` root.
- The repository has its own docs layout: follow that layout and tell the user.
  Two trees split the truth.
- Another skill asks for a docs tree outside `docs/<feature>/`: refuse. The
  rule in `AGENTS.md` beats that skill.

Index rules:

- Add the row when the feature starts, with one link to requirements. Add a
  link when each new doc exists.
- The index status copies the status in `requirements.md`.

Templates for the docs: `references/templates.md` next to this file. Read it
before you write the first doc.

## 2. Order and approval

0. Put the work on its own branch before you write any doc. See section 2a.
1. Write `requirements.md` and `design.md`.
2. Stop one time. The user reviews both docs. This is the only planned stop.
3. Write `tasks.md` and the wave files after approval.

Status line in `requirements.md`:

- `draft` while you write or the user reviews.
- `planned` when all three docs exist.
- `done` when every task carries `[x]`.

## 2a. Branch first

- Name the branch `feat/<feature>`. It matches `docs/<feature>/`.
- Pull the default branch up to date, then branch from it.
- You are already on a non-default branch: keep it and tell the user. Do not
  put a second feature branch on top.
- The tree has uncommitted changes: stop and ask before you switch. Do not
  stash or discard them.
- You resume a feature: switch to its `feat/<feature>` branch. Do not make a
  new one.

## 3. Questions: ask what blocks, decide the rest

Requirements raise many questions. One question at a time stops the work, and
most questions have a good default. Put each question in one of two groups.

**Ask now** when a wrong guess costs a lot, or the choice belongs to the user:

- scope or user-visible behaviour that the user owns and did not state
- hard to undo: data formats, public APIs, migrations, deletes
- security, privacy, cost, or other people and systems
- two options with real trade-offs, and only the user knows the deciding fact
- your default goes against something the user said

Collect all blocking questions first. Ask them together in one ask-user call
(up to 4). Put your recommended option first. Do not ask one by one.

**Decide and record** the rest: names, file places, a library choice between
near-equals, edge cases with a clear convention, order. Pick the choice you
can defend in review, and continue.

Put each decided question in the **Decisions made for you** table at the end
of `requirements.md`: the question, your choice, a one-line reason. The user
reads the table at the approval stop and can change any row.

Not sure which group? Decide and record. A recorded decision costs the user
one look. A question costs the user a context switch.

## 4. Size each doc to its job

Requirements stay short, so the user can review them fast. Design and tasks
carry more context. A new session or a child must do the work without a new
search of the code and without a guess at intent.

**requirements.md**: under about 60 lines.

- One line for each requirement. A requirement that needs a paragraph is two
  requirements, or it belongs in design.
- An anti-goal is a real failure you fear, not a goal turned around.

**design.md**: about 100 to 200 lines. Scale it to the feature. It answers:

- **Current state**: what exists today that the feature touches. Real paths,
  functions, types, commands. Read the code first. A design from the request
  alone guesses at the seams.
- **Approach**: how it works, in the order things happen. Name the file for
  each step. Prose or a numbered list is fine here.
- **Data and interfaces**: the types, signatures, formats, flags, or config
  keys that change. Write them as code.
- **Edge cases and errors**: what happens on empty, missing, bad, or
  concurrent input.
- **Decisions**: each with its reason and the alternative it beat.
- **Testing**: how each requirement is proven, as a command or a check.
- **Risks**: what can break, and the guard or the rollback.

**tasks.md and wave files**: one block for each task. The first line is the
task line, for grep. Indented sub-bullets under it carry why, context, steps,
done-when, and watch-outs. See the task block template. A child with only the
block and the design sections it cites can finish the task.

For all three docs:

- Write only sections with entries. No empty headings, no "N/A".
- Do not repeat. Cite `R-3` or `D-2`, do not copy it.
- Context means facts the reader cannot get cheaply: paths, names, traps,
  reasons. Not background the reader already knows.

Design passes about 200 lines, or tasks pass about 15: the feature is
probably two features. Tell the user.

## 5. ID scheme

Number every item. Cite the IDs in the other docs, so each task traces back to
its reason.

| Prefix | Meaning | File |
| --- | --- | --- |
| `R-` | behaviour | requirements |
| `N-` | quality attribute | requirements |
| `NG-` | non-goal (out of scope) | requirements |
| `AG-` | anti-goal (failure to prevent) | requirements |
| `C-` | constraint | requirements |
| `Q-` | question the user answered | requirements |
| `A-` | decision made for the user | requirements |
| `D-` | design decision | design |

## 6. Waves

A wave is a set of tasks that run at the same time. Tasks in one wave touch
different files.

Use `waves/wave-<n>.md` when either check is true:

- The feature has two or more parallel groups.
- The feature has more than 8 tasks.

Keep every task in `tasks.md` when both checks are false. Do not judge a
feature small. Use the two checks.

Rules:

- Two tasks that touch one file go in different waves. Parallel children then
  never collide.
- `design.md` names the interfaces that waves share, before wave 1 starts.
  Parallel children then build to one contract.
- A wave starts after the waves it depends on are done.
- Each wave file says what works after the wave that did not work before.
- Keep each task line on one line, even when the line is long. One line stays
  greppable for resume. Detail goes in the indented sub-bullets under it.

```text
- [ ] W1-T1 <task> | files: <paths> | test: <command> | commit: <type(scope): subject>
  - Why: R-2, D-1
  - Context: <what to read first>
  - Steps: <numbered concrete changes>
  - Done when: <observable result>
  - Watch: <trap, if any>
```

The `test` field is a command. Its exit status proves the task. A description
is not a test. A task that deploys names one target, for example `chezmoi
apply` with one path.

## 7. Dispatch

Use `pi-subagents` for parallel tasks. Do not write your own dispatch code.

- One writer for each file set. Two children never write one file.
- Give each child its whole task block and the design sections it cites. The
  test command is the success signal.
- Read each child's diff before you check its box. A self-reported pass is not
  proof.
- Do integration and wiring tasks yourself.
- A launch fails: report it and stop. Do not switch to another tool.

## 8. Progress and resume

Progress lives in the files, so any session can continue the work.

- On resume, switch to the feature branch. Then read `tasks.md`, then the
  first wave with an unchecked task. Start at the first unchecked task.
- Flip the checkbox in the same commit as the task work. Batched flips make
  the files lie about what is done.
- Do not repeat a task that carries `[x]`. Check the file, not your memory.

Wave index lines in `tasks.md`. Update the counts in the same commit:

```text
- [x] W1 3/3 [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 [wave-2.md](waves/wave-2.md)
```

## 9. Checks

Before the final report, confirm:

- The work is on `feat/<feature>`, not on the default branch.
- The index has one row for the feature, and its status matches
  `requirements.md`.
- Each ID in design and tasks exists in requirements.
- Design covers current state, approach, edge cases, and testing.
- Each task block has why, context, steps, and done-when.
- The wave decision follows the two checks in section 6.
- The next task you report is the first unchecked task.

Then tell the user how many questions you asked and how many you decided.
Point them to the **Decisions made for you** table.
