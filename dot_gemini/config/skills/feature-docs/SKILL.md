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

Each feature gets one index row and three short docs. The docs let the user
review a plan in a couple of minutes. They also let a fresh session resume from
the files alone, with no chat history. Every rule below serves one of those two
goals.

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
- The project docs predate this standard: run the `docs-migrate` skill first.
- If the repo already has its own docs or ADR layout, follow it and tell the
  user. A second tree beside it splits the truth in two.
- Another skill asks for a docs tree outside `docs/<feature>/`: refuse. The
  rule in `AGENTS.md` beats that skill.
- Add the index row when the feature starts, with a link to requirements only.
  Add more links as each doc appears. The status there copies the status line
  in `requirements.md`.

Templates for all three docs: [references/templates.md](references/templates.md).
Read it before writing the first doc.

## Branch before the first doc

1. Draft `requirements.md`. Leave the name open until step 2.
2. Name the branch `feat/<feature>`, the same name as `docs/<feature>/`.
3. Create the branch here, then commit the draft on it. Never commit the draft
   on the default branch.

- Branch from the default branch after a pull.
- Already on another branch: keep it and say so. Do not stack.
- Dirty tree: stop and ask. Never stash or discard.
- Resume: switch to the existing `feat/<feature>`.
- A new `R-` id means a new feature. A fix with no new requirement uses
  `fix/<name>` and gets no feature docs.

## Order and approval

1. Write `requirements.md` and `design.md`.
2. Stop once for user review of both. This is the only planned interruption.
3. Write `tasks.md` (and wave files) after approval.

Status line in `requirements.md`: `draft` while you write or the user reviews
it, `planned` when all three docs exist, `done` when every task is checked.

## Questions: ask only what blocks, decide the rest

Writing requirements surfaces many questions. Interrupting the user for each
one stalls the work, and most have a defensible default. So sort every question
into one of two buckets.

**Answer it yourself first.** Before any question, try to answer it from the
code, the existing docs, what the user already said, and best practice. If you
can name a default you would defend in review, it is not a question: decide it
and record it. Never ask something the repo or common practice already answers,
and never ask to confirm an obvious choice.

**Ask now** only when all three hold:

- the repo, the docs, and best practice do not settle it
- the deciding fact is only in the user's head, or it is about scope or
  behaviour the user owns
- a wrong guess is costly to undo: data formats, public APIs, migrations,
  deletions, security, privacy, cost, or anything touching other people or
  systems

A default that would contradict something the user said earlier also goes in
this bucket.

Gather all blocking questions first. Then ask them together in one `ask_question`
call (up to 4, recommended option first). Do not ask them one at a time.

**Decide and record** everything else: naming, file placement, library choice
between near-equals, edge-case handling with an obvious convention, ordering,
and any scope or trade-off call that a reversible default covers. Pick what you
would defend in review and keep going.

Every decided question goes in the **Decisions made for you** table at the end
of `requirements.md`. Give the question, your choice, and a one-line reason.
The user reviews the rows at the approval stop and can override any of them
cheaply. When unsure which bucket a question belongs in, decide it and record
it. A recorded decision costs the user one glance. A needless question costs a
context switch.

The table is the user's audit trail. They return to it to revisit each choice
and raise an issue with any row they disagree with. Write each row so it
stands alone, with the real alternative you rejected, and leave no choice out
of it.

## Size each doc to its job

Requirements stay terse so the user can review them fast. Design and tasks
carry enough context for a fresh session or a subagent. That reader can do the
work with no new search of the code and no guess at intent.

**requirements.md**: under ~60 lines.

- One line per requirement. A requirement that needs a paragraph is two
  requirements or belongs in design.
- Anti-goals are failures you actually fear, not goals negated.

**design.md**: ~100-200 lines, scaled to the feature. It must answer:

- **Current state**: what exists today that the feature touches. Real paths,
  functions, types, commands. Read the code before you write this. A design
  from the request alone guesses at the seams. In a large repo, delegate broad
  exploration to the built-in `research` subagent with `Model: "flash"` (or
  query `codescan tool` when indexed) so raw file reads stay out of the
  planning context.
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
greppable task line. Indented sub-bullets under it carry why, context, steps,
done-when, and watch-outs (see the task block template). Write each block so
an agent given only that block and the design sections it cites could finish
the task. Because implementation workers run on a lighter model by default,
make `Context`, `Steps`, and `Watch` concrete enough to execute without
guessing.

For all three:

- Only include sections that have entries. No empty headings, no "N/A".
- Never restate: cite `R-3` or `D-2` instead of repeating it.
- Context means facts the reader cannot cheaply get: paths, names, gotchas,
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
- Each wave file says what works after the wave that did not before.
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
description. If a task deploys something, it names one target, for example
`chezmoi apply` with one path.

## Implementation

This skill stops when the docs are `planned`. The `feature-implement` skill
runs the tasks, tracks progress, and resumes. Start `feature-implement` in a
fresh session (optionally on a lighter coordinator model) so it does not carry
planning chat history. Write the wave index lines in `tasks.md` in this format,
so it can update the counts:

```text
- [x] W1 3/3 [wave-1.md](waves/wave-1.md)
- [ ] W2 1/4 [wave-2.md](waves/wave-2.md)
```

## Before reporting back

Check, then tell the user briefly:

- work on `feat/<feature>`, proved by `git branch --show-current` and `ls docs`
- index row exists once, status matches `requirements.md`
- IDs cited in design and tasks exist in requirements
- design covers current state, approach, edge cases, and testing
- every task block has why, context, steps, and done-when
- wave decision follows the two checks
- the next task you name is the first unchecked one
- how many questions you asked vs decided, and point them at the
  **Decisions made for you** table
