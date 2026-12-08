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
```

## design.md

```markdown
# <feature>: design

<One paragraph: the mechanism in plain words.>

## Components

| Component | Responsibility | Serves |
| --- | --- | --- |
| <file or module> | <one line> | R-1, R-2 |

## Shared interfaces

<Only when waves apply. Signatures, file formats, or schemas that more than one
wave depends on. Code block, no prose.>

## Decisions

| ID | Decision | Why | Serves |
| --- | --- | --- | --- |
| D-1 | <choice> | <reason, rejected alternative> | R-3 |

## Wave order

<Only when waves apply.> W1 -> W2 -> W3. <One line per dependency edge.>
```

## tasks.md (no waves)

```markdown
# <feature>: tasks

**Progress:** 0/<n>

- [ ] T1 <task> | files: <paths> | test: <command> | commit: <type(scope): subject>
```

## tasks.md (with waves)

```markdown
# <feature>: tasks

**Progress:** 0/<n> tasks across <w> waves

- [ ] W1 0/3 [wave-1.md](waves/wave-1.md)
- [ ] W2 0/4 [wave-2.md](waves/wave-2.md)
```

## waves/wave-<n>.md

```markdown
# <feature>: wave <n>

Depends on: <W1, or none>

- [ ] W<n>-T1 <task> | files: <paths> | test: <command> | commit: <type(scope): subject>
```
