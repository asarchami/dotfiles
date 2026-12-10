# Engineering ground rules

Cross-project rules, each with the incident that earned it. The incident stays
on purpose: a bare imperative gets rationalized around. Project-level
`CLAUDE.md` files override these.

## Scope

- **Do exactly what was asked. Raise adjacent concerns as a question, not an
  action.** The biggest source of friction: a month of sessions showed 25
  rejected actions and 17 wrong-approach flags, almost all a narrow request
  ("commit") growing extra checks, edits and questions until interrupted.
  Say it, don't do it.

## Feature docs

- **Every feature gets docs, in one place.** `docs/README.md` is the index,
  `docs/<feature>/` holds the docs, the `feature-docs` skill is the procedure.
  No other tree (`docs/superpowers/`, `docs/specs/`); this beats any skill that
  asks for one. Two trees means a fresh session resumes from the wrong plan.

- **A new feature needs a new branch:** `feat/<feature>`, before the first doc.

## Committing

- **Always invoke the `commit-message` skill before writing a commit message.**
  Every commit, including amends and incidental ones. The skill mirrors what
  commitlint (`@commitlint/config-conventional`) enforces; a message from
  memory may fail CI.

- **Commit early and often.** Small, focused commits as work lands. Batched
  work is unreviewable in one lump and hides which change broke things.

## Verification

- **Never read a gate's verdict off the end of a pipe.** In `./gate.sh | tail`,
  `$?` is `tail`'s status, so a failing gate reads as success. This committed
  a broken build once. Redirect to a file and check `$?`, or use `PIPESTATUS`.

- **Never skip static analysis in a gate.** `go vet` caught a shipped
  10-verb/9-argument `Sprintf` that `go build` and `gofmt` missed. Same for
  the type checker or linter in any language.

- **Repro surprising library claims before accepting them.** For a claim like
  "`html/template` escapes `+` to `&#43;`", build the two-line repro. A wrong
  claim either hides a bug or weakens a test assertion, invisibly.

- **Read the diff when a subagent reports all green.** Self-reports aren't
  evidence: a no-op `.gitignore` negation and a missing scan root exiting 0
  both passed an agent's own report and were caught only by real tests.

- **Run new analysis features on real input and sanity-check the headline
  numbers.** Go `TestXxx` functions look exported but are never doc-commented,
  which dragged a doc-coverage metric down. No unit test caught it; the
  aggregate did.

## Delegation

- **Give a subagent a command as its success signal, not a goal.** A
  `<tool> --json | jq '<path>'` with a target converges; "reduce complexity"
  produces taste. Add an anti-gaming rule: one agent cleared duplication
  findings just by rewording the hashed lines.

- **Implementation subagents run on Sonnet.** Pass `model: "sonnet"` to every
  Agent call that writes code. Planning, review, and wiring stay in the main
  session.

- **Do integration and wiring yourself.** Orchestration, CLI flags, UI state.
  Every escaped bug across four phases of one build was at these seams.
