---
name: feature-docs
description: >
  Plan a feature as short, resumable docs: docs/<feature>/requirements.md,
  design.md, tasks.md, plus waves/wave-<n>.md for parallel work, indexed in
  docs/README.md. Use whenever the user starts a feature, asks for a plan,
  spec, requirements, design doc or task list, wants work split into parallel
  waves, resumes a half-done feature ("pick up where we left off"), or
  re-runs it with a feature name to review and refresh that feature's docs.
  Also use when another skill (brainstorming, writing-plans) is about to write a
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

Draft `requirements.md`, then name the branch `feat/<feature>` (the name of
`docs/<feature>/`), create it, and commit the draft there. Never commit the
draft on the default branch.

- Branch from the default branch after a pull.
- Already on another branch: keep it and say so. Do not stack.
- Dirty tree: stop and ask. Never stash or discard.
- Resume work: switch to the existing `feat/<feature>`. A review run never
  switches (see Review run).
- A new `R-` id means a new feature. A fix with no new requirement uses
  `fix/<name>` and gets no feature docs.

## Order and approval

1. Write `requirements.md` and `design.md`.
2. Stop once for user review of both. This is the only planned interruption.
3. Write `tasks.md` (and wave files) after approval.

Status line in `requirements.md`: `draft` while you write or the user reviews
it, `planned` when all three docs exist, `done` when every task is checked.

## Review run

The user runs this skill again and names a feature. Treat it as a review of
that feature's docs, not a new feature.

1. **Gate.** Run `git branch --show-current`. It must be `feat/<name>`, and
   `docs/<name>/requirements.md` must exist. Otherwise do nothing: change no
   file, switch no branch, and tell the user the current branch and which
   feature it holds.
2. **Review requirements and design.** Read both, the code they touch, and the
   index row. Fix what you find in the docs themselves:
   - gaps: a behaviour, edge case, error path, or constraint no `R-`, `N-`, or
     `D-` covers; an `R-` or `N-` the design never mentions
   - contradictions: between requirements, between a decision and a
     requirement, or between design and the code as it stands
   - design quality: it follows the language and project best-practice skills
     and the rules in `AGENTS.md`, names the real seams, and tests each
     requirement with a command
   - when the repo is indexed, use the `codescan` skill (`find_symbol`,
     `get_impact`, `get_callers`) to check the current-state and blast-radius
     claims, and to spot duplication the design should reuse
3. **Tasks and waves.** After both docs hold, no approval stop. If `tasks.md`
   does not exist, write it and any waves as usual. If it does, make it match
   the docs: add tasks for new or changed `R-` and `N-`, update `Why`,
   `Context`, and `Steps` where the design changed, drop tasks whose
   requirement is gone, and redo the wave split and index counts. Never
   uncheck a `[x]` task: add a new `[ ]` task for the changed part. A `done`
   feature that gains a task goes back to `planned`.
4. Apply the questions rules below. Record each change that matters as a row
   in **Decisions made for you** or **Open items**, and run the coverage
   check from "Before reporting back".
5. Report: what you changed in requirements and design, what changed in tasks
   and waves, and the decisions and open items you added.

## Questions: decide, ask only what blocks

Most questions have a defensible default, and asking stalls the work. Answer
each from the code, the existing docs, what the user said, and best practice.
A default you would defend in review is not a question: decide it and record
it. Never ask to confirm an obvious choice.

Ask only when all three hold:

- the repo, the docs, and best practice do not settle it
- the deciding fact is only in the user's head, or it is scope or behaviour the
  user owns
- a wrong guess is costly to undo: data formats, public APIs, migrations,
  deletions, security, privacy, cost, or other people's systems

A default that contradicts something the user said earlier also counts. Gather
every blocking question and ask them together in one `ask_question` call (up
to 4, recommended option first).

Record every decided question in the **Decisions made for you** table at the
end of `requirements.md`: the question, your choice, the alternative you
rejected, a one-line why. It is the user's audit trail. They revisit it at the
approval stop and raise any row they disagree with, so each row stands alone
and no choice goes unrecorded. When unsure, decide and record.

**Open items** are what a decision cannot close: work deferred, a known gap, a
risk left unfixed, a step only the user can do. Record each in the **Open
items** table in `requirements.md`. A fact that lives only in your reply is
lost when the session ends.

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

Every `R-` and `N-` in requirements must be covered by at least one task, and
every task's `Why:` line must cite at least one `R-` or `N-`. A requirement no
task cites is unplanned work. A task that cites none is scope nobody asked for:
cut it or add the requirement.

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
| `O-` | open item: deferred, unresolved, or needs the user | requirements |
| `D-` | design decision | design |

## Waves

A wave is a set of tasks that can run in parallel because they touch different
files. Use `waves/wave-<n>.md` when either is true:

- the feature has two or more parallel groups, or
- the feature has more than 8 tasks.

Otherwise keep every task in `tasks.md`. Apply the two checks, not a feel for
size.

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

- work is on `feat/<feature>`, proved by `git branch --show-current` and `ls docs`
- one index row, status matching `requirements.md`
- cited IDs exist in requirements; design covers current state, approach, edge
  cases, and testing
- every task block has why, context, steps, and done-when; the wave decision
  follows the two checks
- every `R-` and `N-` appears in a task's `Why:` line, and every task cites one;
  prove it with
  `for id in $(grep -oE '\b[RN]-[0-9]+' requirements.md | sort -u); do grep -rqE "Why:.*\b$id\b" tasks.md waves 2>/dev/null || echo "uncovered $id"; done`
  which prints nothing
- the next task you name is the first unchecked one
- questions asked vs decided, pointing at **Decisions made for you**; each open
  item you mention has a row in **Open items**
