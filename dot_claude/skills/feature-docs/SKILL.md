---
name: feature-docs
description: >
  Plan a feature as short, resumable docs: docs/<feature>/requirements.md,
  design.md, tasks.md, plus waves/wave-<n>.md for parallel work, indexed in
  docs/README.md. Use whenever the user starts a feature, asks for a plan,
  spec, requirements, design doc or task list, wants work split into parallel
  waves, or resumes a half-done feature ("pick up where we left off"). Also
  use when another skill (brainstorming, writing-plans) is about to write a
  spec or plan: its output belongs in these docs, never in docs/superpowers/
  or docs/specs/.
---

# Feature docs

Each feature gets one index row and three short docs. The docs exist so the
user can review a plan in a couple of minutes and so a fresh session can resume
from the files alone, without chat history. Every rule below serves one of
those two goals.

## Layout

```text
docs/README.md                    index: feature | status | links
docs/<feature>/requirements.md    what and why, numbered
docs/<feature>/design.md          how, with decisions tied to requirements
docs/<feature>/tasks.md           ordered tasks, or the wave index
docs/<feature>/waves/wave-<n>.md  task lines, only when waves apply
```

- The first feature in a repo with no `docs/` goes in `docs/initial/`.
- Feature docs never sit at the `docs/` root.
- If the repo already has its own docs or ADR layout, follow it and tell the
  user. A second tree beside it splits the truth in two.
- Add the index row when the feature starts, with a link to requirements only.
  Add more links as each doc appears. The status there copies the status line
  in `requirements.md`.

Templates for all three docs: [references/templates.md](references/templates.md).
Read it before writing the first doc.

## Branch first

Before writing any doc for a new feature, put the work on its own branch.

- Name it `feat/<feature>`, matching `docs/<feature>/`.
- Branch from the default branch after pulling it up to date.
- Already on a non-default branch: keep it and tell the user. Don't stack a
  second feature branch on top.
- Uncommitted changes in the tree: stop and ask before switching. Never stash
  or discard them yourself.
- Resuming a feature: switch to its existing `feat/<feature>` branch instead
  of creating one.

## Order and approval

1. Write `requirements.md` and `design.md`.
2. Stop once for user review of both. This is the only planned interruption.
3. Write `tasks.md` (and wave files) after approval.

Status line in `requirements.md`: `draft` while being written or reviewed,
`planned` when all three docs exist, `done` when every task is checked.

## Questions: ask only what blocks, decide the rest

Writing requirements surfaces many questions. Interrupting the user for each
one stalls the work, and most have a defensible default. So sort every question
into one of two buckets.

**Ask now** when a wrong guess is expensive or not yours to make:

- scope or user-visible behaviour the user clearly owns and hasn't stated
- hard to reverse later: data formats, public APIs, migrations, deletions
- security, privacy, cost, or anything touching other people or systems
- two options with real trade-offs where the deciding fact is only in the
  user's head
- your default would contradict something the user said earlier

Gather all blocking questions first, then ask them together in one
`AskUserQuestion` call (up to 4, recommended option first). Don't drip them
out one by one.

**Decide and record** everything else: naming, file placement, library choice
between near-equals, edge-case handling with an obvious convention, ordering.
Pick what you'd defend in review and keep going.

Every decided question goes in the **Decisions made for you** table at the end
of `requirements.md`: the question, what you chose, one-line why. The user
reviews them all at the approval stop and can override any row cheaply. When
unsure which bucket a question belongs in, decide it and record it. A recorded
decision costs the user one glance; a needless question costs a context switch.

## Size each doc to its job

Requirements stay terse so the user can review them fast. Design and tasks
carry enough context that a fresh session or a subagent can do the work
without re-exploring the codebase or guessing at intent.

**requirements.md**: under ~60 lines.

- One line per requirement. A requirement that needs a paragraph is two
  requirements or belongs in design.
- Anti-goals are failures you actually fear, not goals negated.

**design.md**: ~100-200 lines, scaled to the feature. It must answer:

- **Current state**: what exists today that the feature touches. Real paths,
  functions, types, commands. Read the code before writing this; a design
  written from the request alone guesses at the seams.
- **Approach**: how it works, in the order things happen, naming the file each
  step lives in. Prose or a numbered list is fine here.
- **Data and interfaces**: the types, signatures, formats, flags, or config
  keys that change, as code.
- **Edge cases and errors**: what happens on empty, missing, malformed, or
  concurrent input.
- **Decisions**: each with its reason and the alternative it beat.
- **Testing**: how each requirement is proven, as a command or check.
- **Risks**: what could break and the guard or rollback.

**tasks.md and wave files**: one block per task. The first line is the
greppable task line; indented sub-bullets under it carry why, context, steps,
done-when, and watch-outs (see the task block template). Write each block so
an agent given only that block and the design sections it cites could finish
the task.

For all three:

- Only include sections that have entries. No empty headings, no "N/A".
- Never restate: cite `R-3` or `D-2` instead of repeating it.
- Context means facts the reader can't cheaply get: paths, names, gotchas,
  reasons. Not background the reader already knows.

If design passes ~200 lines or tasks pass ~15, the feature is probably two
features. Say so.

## IDs

Number every item and cite IDs across docs so a reader can trace any task back
to its reason.

| Prefix | Meaning | Lives in |
| --- | --- | --- |
| `R-` | behaviour | requirements |
| `N-` | quality attribute | requirements |
| `NG-` | non-goal (out of scope) | requirements |
| `AG-` | anti-goal (failure to prevent) | requirements |
| `C-` | constraint | requirements |
| `Q-` | question asked and answered by the user | requirements |
| `A-` | decision made for the user (assumption) | requirements |
| `D-` | design decision | design |

## Waves

A wave is a set of tasks that can run in parallel because they touch different
files. Use `waves/wave-<n>.md` when either is true:

- the feature has two or more parallel groups, or
- the feature has more than 8 tasks.

Otherwise keep every task in `tasks.md`. Apply the two checks rather than
judging the feature small.

- Two tasks that touch one file go in different waves, so parallel agents
  never collide.
- `design.md` names the interfaces waves share before wave 1 starts, so
  parallel agents build to the same contract.
- A wave starts only after the waves it depends on are done.
- Each wave file says what works after the wave that didn't before.
- The task line stays on one line, even when long. One line stays greppable
  for resume. Detail goes in the indented sub-bullets beneath it.

```text
- [ ] W1-T1 <task> | files: <paths> | test: <command> | commit: <type(scope): subject>
  - Why: R-2, D-1
  - Context: <what to read first>
  - Steps: <numbered concrete changes>
  - Done when: <observable result>
  - Watch: <gotcha, if any>
```

The `test` field is a command whose exit status proves the task, not a
description. If a task deploys something, it names one target.

## Dispatch

Implement every task through the Agent tool with `model: "sonnet"`, whether
it sits in a wave or in `tasks.md`. The main session stays on its own model
for orchestration, review, and wiring.

For parallel waves, follow the `parallel-agent-waves` skill. From this skill,
carry over:

- one writer per file set; two agents never write one file
- each agent gets its whole task block plus the design sections it cites,
  with the test command as its success signal
- read each agent's diff before checking its box; a self-reported pass is not
  evidence
- do integration and wiring tasks yourself

## Progress and resume

Progress lives in the files so any session can pick up the work.

- On resume, check out the feature's branch, then read `tasks.md`, then the
  first wave with an unchecked task. Start at the first unchecked task.
- Flip the checkbox in the same commit as the task work. Batched flips leave
  the files lying about what is done.
- Never redo a task marked `[x]`. Trust the file over memory.
- Write commit messages with the `commit-message` skill.

Wave index lines in `tasks.md`, counts updated in the same commit:

```text
- [x] W1 3/3 [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 [wave-2.md](waves/wave-2.md)
```

## Before reporting back

Check, then tell the user briefly:

- work is on `feat/<feature>`, not the default branch
- index row exists once, status matches `requirements.md`
- IDs cited in design and tasks exist in requirements
- design covers current state, approach, edge cases, and testing
- every task block has why, context, steps, and done-when
- wave decision follows the two checks
- the next task you name is the first unchecked one
- how many questions you asked vs decided, and point them at the
  **Decisions made for you** table
