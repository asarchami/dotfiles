# Templates

Drop any section that would be empty. Placeholders are in `<angle brackets>`.

## requirements.md

```markdown
# <feature>: requirements

**Status:** draft

<One paragraph: the problem, who has it, what changes when this ships.>

## Behaviours

| ID | Requirement |
| --- | --- |
| R-1 | <one observable behaviour> |

## Quality attributes

| ID | Requirement |
| --- | --- |
| N-1 | <measurable: latency, size, compatibility> |

## Out of scope

| ID | Item |
| --- | --- |
| NG-1 | <thing someone might expect but won't get> |
| AG-1 | <failure this design must prevent> |

## Constraints

| ID | Constraint |
| --- | --- |
| C-1 | <fixed fact: platform, file location, dependency> |

## Answered by you

| ID | Question | Answer |
| --- | --- | --- |
| Q-1 | <question asked> | <user's answer> |

## Decisions made for you

Override any row by telling me the ID and what you want instead.

| ID | Question | Chose | Why |
| --- | --- | --- | --- |
| A-1 | <question you didn't ask> | <choice> | <one line> |

## Open items

| ID | Item | Needs | Blocks done |
| --- | --- | --- | --- |
| O-1 | <deferred work, known gap, or unfixed risk> | <who or what resolves it> | yes / no |
```

## design.md

```markdown
# <feature>: design

<One or two paragraphs: the mechanism in plain words, and the shape of the
change: new code, a refactor of existing code, or config only.>

## Current state

<What exists today that this feature touches or builds on. Name real paths,
functions, types, and commands. Note any behaviour the change must preserve.>

- `<path>`: <what it does now, what changes>

## Approach

<How it works, in the order things happen: input, steps, output. Short prose
or a numbered list. Name the files each step lives in.>

1. <step> (`<path>`)

## Components

| Component | Responsibility | New / changed | Serves |
| --- | --- | --- | --- |
| `<path or module>` | <one line> | new | R-1, R-2 |

## Data and interfaces

<Types, signatures, file formats, config keys, CLI flags, or schemas the
feature adds or changes. Code block. Mark which ones waves share.>

## Edge cases and errors

| Case | Behaviour | Serves |
| --- | --- | --- |
| <empty input, missing file, bad config, concurrent run> | <what happens> | R-4 |

## Decisions

| ID | Decision | Why | Rejected | Serves |
| --- | --- | --- | --- | --- |
| D-1 | <choice> | <reason> | <alternative and why not> | R-3 |

## Testing

| Requirement | How it is proven | Command or check |
| --- | --- | --- |
| R-1 | <unit / integration / manual> | `<command>` |

## Risks

| Risk | Mitigation |
| --- | --- |
| <what could go wrong: migration, perf, compat> | <guard, fallback, rollback step> |

## Wave order

<Only when waves apply.> W1 -> W2 -> W3. <One line per dependency edge, and
why it is an edge.>
```

## Task block

Used in `tasks.md` and in wave files. The first line stays on one line. The
sub-bullets are indented under it.

```markdown
- [ ] T1 <task> | files: <paths> | test: <command> | commit: <type(scope): subject>
  - Why: <R-1, D-2>
  - Context: <what to read first: paths, functions, the design section>
  - Steps:
    1. <concrete change, naming the file and function>
    2. <next change>
  - Done when: <observable result beyond the test passing>
  - Watch: <a gotcha, a thing not to touch, an ordering trap>
```

Omit `Watch` when there is nothing to warn about. Keep `Steps` to the changes
a reader could not guess from the task name.

## tasks.md (no waves)

```markdown
# <feature>: tasks

**Progress:** 0/<n>

<One line: the order of the tasks and why, if it isn't obvious.>

<task blocks, T1..Tn>
```

## tasks.md (with waves)

```markdown
# <feature>: tasks

**Progress:** 0/<n> tasks across <w> waves

- [ ] W1 0/3 [wave-1.md](waves/wave-1.md) <one line: what the wave delivers>
- [ ] W2 0/4 [wave-2.md](waves/wave-2.md) <one line: what the wave delivers>
```

## waves/wave-<n>.md

```markdown
# <feature>: wave <n>

Depends on: <W1, or none>
Delivers: <what works after this wave that did not before>
Shared interfaces: <design.md section this wave builds to, or none>

<task blocks, W<n>-T1..W<n>-Tm>

## Decisions made during implementation

<Added by `feature-implement`. Drop while empty.>

## Open items

<Added by `feature-implement`. Drop while empty.>
```
