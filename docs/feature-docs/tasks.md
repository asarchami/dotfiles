# feature-docs: tasks

**Waves:** none. This feature has one parallel group, so `tasks.md` holds every
task (R-6). The file stays below 60 lines (R-8).

**Progress:** 6 of 6 done.

- [x] T1 Add the docs index
  - test: open `docs/README.md` and confirm 10 reference links resolve.
  - commit: `docs: add docs index and reference links`
- [x] T2 Add the feature-docs skill
  - test: read the frontmatter. Confirm `name: feature-docs` and the words
    "start a feature" in `description`.
  - commit: `feat(skills): add feature-docs skill`
- [x] T3 Replace the Project docs section
  - test: the contract is three body lines. The guard line is present (R-12).
  - commit: `refactor(agents): move feature docs procedure to skill`
- [x] T4 Apply and check the live files
  - test: `diff dot_pi/agent/AGENTS.md ~/.pi/agent/AGENTS.md` prints nothing.
    The same check passes for the skill file.
  - commit: none. This task changes no tracked file.
- [x] T5 Verify the wave rule on paper
  - test: a feature with two parallel groups yields `waves/wave-1.md`, and a
    feature with one group keeps every task in `tasks.md` (R-6, R-7).
  - commit: none. This task verifies the rule.
- [x] T6 Add progress tracking to the skill
  - test: the skill names the checkbox format, the wave index counts, and the
    resume rule (R-13, R-14, R-15, R-16).
  - commit: same commit as the docs change.

## Open check

T5 in the first plan asked for a live run in a fresh session. A file check
cannot prove that the skill fires. Run one live feature before the team relies
on the skill (R-10, R-11).
