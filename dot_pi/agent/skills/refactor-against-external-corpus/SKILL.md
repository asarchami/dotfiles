---
name: refactor-against-external-corpus
description: Use when refactoring code that produces the project's own numbers or output (analyzers, formatters, parsers, report generators, pricing/scoring engines), or when running any measurement tool whose build provenance is unclear. Covers proving byte-identical behaviour against a fixed external corpus, and building measurement tools from source rather than trusting a binary lying around.
---

# Proving a refactor with a measurement you can trust

Two failure modes, one root: **the measurement itself was wrong, and it looked
fine.**

## Rule 1 — refactor proofs need an external corpus

When refactoring something that produces the tool's own output, prove behaviour
against a fixed **external** corpus, not this repo.

A self-scan cannot detect a behavioural change, because the codebase being
measured is the one that changed. If the analysis engine quietly starts counting
something differently, every figure the tool reports is invalidated, and running
it on your own source before and after will show a difference you will
misattribute to the refactor's effect on the code.

The check that means something:

1. Pin a third-party repository at an exact version — a real one, big enough to
   exercise the paths, and frozen so it cannot drift.
2. Build the tool from the pre-refactor commit. Run it against the corpus. Save
   the output.
3. Build from the post-refactor commit. Run it against the same corpus.
4. **Diff the raw output. Byte-identical, or the refactor changed behaviour.**

Scanning bubbletea v1.3.10 with binaries built before and after a `metrics`
refactor produced byte-identical JSON. That is the evidence; a passing unit suite
is not.

If the output legitimately *should* change, the diff is still the deliverable —
now you are reviewing an explicit, enumerated list of changes rather than hoping
nothing else moved.

## Rule 2 — build the measurement tool from source

**Never trust a binary lying around.** A packaged skill originally preferred an
existing `./codescan` if one was present, and silently reported numbers from an
hour-old build — showing suppressed findings that had already been fixed, from
dead code. Nobody noticed, because the output looked exactly like a real result.

A measurement tool that is confidently wrong is worse than one that is missing. A
missing tool fails loudly and you go install it; a stale tool produces a number
you then make decisions against.

So: build from source in the current working tree, every time, and prefer a
temp-directory binary over one in the repo root that could be anything. The
seconds you save reusing a binary are not worth the class of bug it admits.

## Both rules generalize

Anything whose *output* is the product — a formatter, a code generator, a query
planner, a scoring or pricing engine, a data pipeline — has this shape. The test
suite checks the cases you thought of. The corpus diff checks the ones you
didn't.
