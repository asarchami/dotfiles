# feature-docs: requirements

**Status:** planned

Move the feature documentation procedure out of `AGENTS.md` into one skill.
Keep a short contract in `AGENTS.md`. Add waves as the unit of parallel work.

## Behaviours

| ID | Requirement |
| --- | --- |
| R-1 | Every feature has an index entry plus three docs: requirements, design, tasks. |
| R-2 | `requirements.md` holds numbered requirements. |
| R-3 | `design.md` holds the mechanism, and each decision names the requirement it serves. |
| R-4 | `tasks.md` holds ordered tasks. Each task names one test step and one commit step. |
| R-5 | A wave is one body of work. A wave holds tasks that touch different files. |
| R-6 | A feature with one parallel group keeps every task in `tasks.md`. |
| R-7 | A feature with two or more parallel groups puts task detail in `waves/wave-<n>.md`. |
| R-8 | A feature whose `tasks.md` passes 60 lines puts task detail in `waves/wave-<n>.md`. |
| R-9 | `design.md` names the interfaces that tasks share inside one wave, and names the wave order. |
| R-10 | The agent applies the skill when the user asks to start a feature. The user does not ask for docs. |
| R-11 | The agent stops and asks when the repository already has a different docs layout. |
| R-12 | The agent stops when another skill requests a docs tree outside `docs/<feature>/`. |
| R-13 | Each task in a wave file carries a markdown checkbox. A finished task shows `[x]`. |
| R-14 | `tasks.md` lists each wave with a checkbox and a done count. |
| R-15 | A new session reads `tasks.md` first, then starts at the first unchecked task. |
| R-16 | The agent flips the checkbox in the same commit as the task work. |
| R-17 | A task list without waves carries checkboxes in `tasks.md`. |

## Quality attributes

| ID | Requirement |
| --- | --- |
| N-1 | The `AGENTS.md` contract uses four lines or fewer. |
| N-2 | The system uses one skill, named `feature-docs`. |
| N-3 | The skill loads only on a trigger match. |
| N-4 | The skill delegates agent dispatch to `pi-subagents`. |
| N-5 | The skill states each wave order rule in one line. |
| N-6 | Progress sits in the task files. A fresh session needs no chat history. |

## Non-goals

| ID | Requirement |
| --- | --- |
| NG-1 | No separate waves skill. |
| NG-2 | No tracker integration, such as GitHub issues. |
| NG-3 | No enforcing hook or extension. |
| NG-4 | No change to the secrets and personal data section. |
| NG-5 | No change to the drive layout for existing reference pages. |

## Anti-goals

| ID | Requirement |
| --- | --- |
| AG-1 | A skill writes `docs/superpowers/` or `docs/specs/`. |
| AG-2 | A feature has no docs because the skill did not fire. |
| AG-3 | The `AGENTS.md` section grows past four lines. |
| AG-4 | The skill repeats dispatch logic that `pi-subagents` already supplies. |
| AG-5 | The skill fires on a repository that already has docs, and adds a second tree. |

## Constraints

| ID | Requirement |
| --- | --- |
| C-1 | `AGENTS.md` lives in chezmoi at `dot_pi/agent/AGENTS.md`. |
| C-2 | A skill lives at `dot_pi/agent/skills/<name>/SKILL.md`. |
| C-3 | A pi skill declares `name` and `description` in frontmatter. |
| C-4 | Pi has no skill tool. The agent loads `SKILL.md` with `read`. |
| C-5 | The skill matches on `description`. The description carries the trigger words. |
| C-6 | The agent applies one target at a time. The agent does not apply the whole source tree. |

## Open questions

| ID | Question | Answer |
| --- | --- | --- |
| OQ-1 | Where do the docs for this feature live? | `docs/feature-docs/`. The feature follows its own layout. |
| OQ-2 | Do reference pages move? | No. They stay at `docs/*.md` and take one index line each. |
