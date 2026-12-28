---
name: parallel-agent-waves
description: Use when splitting implementation work across multiple parallel agents or subagents — building several features at once, large refactors, migrations, or any "do these N independent things" task. Prevents the merge conflicts, duplicated interfaces, and unverifiable self-reports that make naive parallelism slower than working alone.
---

# Parallel agent waves

Running agents in parallel is not the same as running them independently. The
obvious split — one agent per feature — is almost always wrong, because features
are not the unit that conflicts. **Files are.** Two agents building two unrelated
features will still collide if both must touch the router, the settings file, or
the dependency manifest.

The fix is to change where the seam falls, not how many agents you run.

## The three waves

**Wave 0 — you, alone, before anything else starts.** Land every shape that more
than one agent will need: the interfaces, the type definitions, the shared
config, the dependency manifest. Land them as *compiling stubs* that return
errors or empty values. Nothing works yet; everything type-checks.

**Wave 1 — agents in parallel, strictly disjoint files.** Each agent implements
bodies inside files that no other agent may open.

**Wave 2 — you, alone, again.** Wire the pieces together.

The whole method is: *the only files that get edited concurrently are the ones
nobody edits concurrently.*

## Wave 0: what has to land first

Work backwards from the collision, not forwards from the feature. Before
splitting anything, ask: **which files would two agents both need to open?**
Those files are Wave 0's entire job.

Reliably on that list:

- **Dependency manifests and lockfiles** — `go.mod`/`go.sum`, `package.json`/
  lockfile, `pyproject.toml`, `Cargo.toml`. A lockfile conflict is effectively
  unmergeable. Add every dependency any agent will need, in Wave 0, and tell
  them not to add more.
- **The shared type/interface layer.** If agent A produces something agent B
  consumes, that type is Wave 0's, not A's.
- **Anything registry-shaped** — route tables, plugin registries, style sheets,
  enum lists, i18n catalogs. Two agents appending to the same list conflict on
  the same lines every time.
- **The entry point** that will eventually call all the new code.

The tell that you have it right: after Wave 0, you can hand each agent a list of
files it owns, and no file appears on two lists.

### Stubs, not signatures in a document

Write the stub into the real file, with the real signature, and a doc comment
explaining what it must do and why. Then compile.

```go
// Validate reports whether content parses as lang, returning ErrInvalidSyntax
// when it doesn't. This is the gate that makes applying generated code safe
// rather than hopeful — a model returning plausible-but-broken output is the
// normal failure mode, not the exceptional one.
func Validate(lang, content string) error {
    return errors.New("not implemented")
}
```

A signature in a design document is a suggestion. A signature that compiles is a
contract, and it means every agent's work integrates on the first try because it
was written against something real.

**Gate Wave 0 before fanning out:** the full build, lint, and test suite must be
green. Agents starting from a red tree cannot tell their breakage from yours.

## Wave 1: how to brief an agent

### State file ownership as a prohibition, not a suggestion

> You may ONLY create or edit files under `internal/suggest/`. Other agents are
> working concurrently in this same directory on other packages. Do NOT edit
> anything outside it — especially not `go.mod`, `go.sum`, or shared config. If
> you believe you need a change elsewhere, STOP and report it instead of making
> it. Do NOT run any git command.

The "stop and report" clause matters more than it looks. Agents encountering a
genuine blocker will otherwise fix it helpfully in a file you did not give them,
and you will find out at merge time. Ask them to surface it, and handle it
yourself in Wave 2.

**Forbid git commands.** Agents that commit mid-wave will interleave, stage each
other's half-finished work, and destroy your ability to review each contribution
separately. You commit.

### Give a command as the success signal, not a goal

This is the highest-leverage sentence in the brief. Compare:

> ❌ "Reduce the complexity of this package."
> ✅ "Run this. Baseline is 27.2. Get it under 10.0. Re-run after every change."
> ```
> mytool . --json | jq '[.findings[]|select(.path|startswith("pkg/x/"))]
>   | map(.value/.threshold) | add'
> ```

The first produces taste and a confident summary. The second produces
convergence and a number you can re-measure yourself afterwards. Any executable
check works: a test count, a type-checker's error count, a benchmark, a linter,
a coverage percentage, a byte size.

Also give it a **stopping rule**, or it will grind: *"If three attempts at the
same thing make no progress, leave it, say so, and move on."*

### When there is no executable signal, write a rubric and add a judge

Everything above assumes "better" can be measured by a command. Often it cannot
— visual design, API ergonomics, prose, anything where the answer is taste. The
failure mode there is specific and expensive: you fan out three variants, get
three plausible results, and reject all three, because nothing scored them
against a standard that was never written down.

Parallelism was not the problem. The missing piece was the standard.

So before fanning out on subjective work:

1. **Write the rubric first, and get it agreed.** Four to six weighted criteria,
   scored 1-5, with a sentence on what a 5 looks like. Put it in a file
   (`GROUND_RULES.md`) and confirm it before any agent starts. If you cannot
   write the rubric, you do not yet know what you want, and three agents will
   not discover it for you.
2. **Make the variants genuinely different.** Give each agent a distinct *design
   bet* — "optimise for density", "optimise for first-run legibility",
   "optimise for keyboard-only use" — not three attempts at the same idea. Three
   variations on a theme give you nothing to choose between.
3. **Add a judge that did not write any of them.** A separate agent that reads
   the rubric, inspects and actually *runs* each variant, and scores it with
   concrete evidence per criterion. An implementer cannot review its own work,
   and you should not be the first filter.
4. **Have the judge report one winner**, the strongest single idea worth
   salvaging from each loser, and an explicit *"none of these clear the bar"*
   option. Without that option a judge will always crown something.

You then review one ranked recommendation with reasoning, instead of triaging
three dead ends.

The rubric is the same tool as the jq expression. It is just written in prose
because the domain does not admit a number.

### Pair every metric with an anti-gaming instruction

A metric handed to an optimizer will be optimized. State the forbidden moves
explicitly, in the terms of your metric:

> Do NOT reduce the number by deleting a branch that was doing real work,
> loosening a condition, removing a test case, or suppressing a warning. If a
> finding does not describe a real problem, leave it and explain why. An honest
> 88 beats a gamed 95.

Even so, check. In one run an agent cleared two duplication findings with edits
whose main effect was changing the line text the block hash was computed over.
The edits were defensible individually; the duplication was still there.

### Record hard-won external facts before agents start

Anything you learned the expensive way — an API's exact argument form, a
response shape, a rate limit, a version quirk — goes into a doc comment in the
stub, or a fixture on disk, *before* Wave 1. Otherwise every agent rediscovers it
in parallel, at N times the cost, and some of them get it wrong.

If an external service's response shape matters, **capture one real response and
commit it as a fixture.** Agents will otherwise guess, and their tests will pass
against their guess.

## Wave 2: keep the seams

Do the integration yourself. Wiring is where independently-correct pieces meet,
and where each side's assumptions about the other turn out to be wrong — so it
is where bugs escape even when every agent's own tests pass.

Concretely, keep: the entry point that calls the new code, event/message
routing, flag and configuration plumbing, and anything that updates several
pieces of state together.

## Verifying what comes back

**Read the diff. A passing self-report is not evidence.** Agents report success
sincerely and are sometimes wrong about it. Run the build yourself, and read
what actually changed in the files that matter.

**Re-measure the number yourself.** If you gave an agent a command as its signal,
run that command. It takes seconds and it is the entire point of having used one.

**For behaviour-preserving work, diff outputs, not code.** Build the artifact
before and after, run both against a *fixed external input*, and diff the
results. Use an external input, not the project itself: if the thing you are
measuring is the thing that changed, a self-check cannot detect the difference.

**For anything visual, look at it.** Rendered output cannot be reviewed by
reading its source. Print a frame, open the page, screenshot the screen.

## How many agents

Three to six is the useful range. Below three, the coordination overhead is not
repaid. Above six, Wave 0 has to anticipate too much and you spend longer
specifying boundaries than the agents save you.

Prefer **more waves over more agents**: two waves of three beats one wave of six,
because the second wave gets to see what the first produced.

## When not to use this

- **The work is genuinely one thing.** A single feature with a single natural
  seam does not want three agents; it wants one.
- **The shape is unknown.** If you cannot say what the interfaces are, Wave 0
  cannot land them. Explore first, alone, and parallelize once the shape exists.
- **The task is small.** Under an hour of work total, specifying boundaries costs
  more than it saves.

## Checklist

Before Wave 1 starts:

- [ ] If the output is subjective, a written rubric exists and has been agreed
- [ ] Every file two agents would both need is already landed
- [ ] Dependency manifest final; agents told not to add dependencies
- [ ] Shared interfaces exist as compiling stubs with real signatures
- [ ] Build, lint, and tests all green
- [ ] Each agent's file list written down, and no file is on two lists
- [ ] Each agent has a *command* as its success signal, with a target number
- [ ] Each agent has an anti-gaming instruction and a stopping rule
- [ ] Hard-won external facts are in comments or fixtures, not in your head
- [ ] Agents told: no git commands, and stop-and-report rather than reach outside

After Wave 1 finishes:

- [ ] Build and tests run by you, not reported to you
- [ ] Each agent's success metric re-measured by you
- [ ] Diffs read for the files that matter
- [ ] Behaviour-preserving changes checked against a fixed external input
- [ ] Anything visual actually looked at

## Helper scripts

`scripts/check-overlap.sh` — given each agent's owned paths, reports any file
claimed by two agents, and flags shared files (manifests, lockfiles, config) that
nothing claims but everything touches.

`scripts/preflight.sh` — verifies the tree is committed, builds, and passes tests
before you fan out, so no agent inherits your breakage.
