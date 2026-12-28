---
name: reviewing-rendered-ui
description: Use when building, changing, or reviewing anything that renders — a TUI, an HTML page or dashboard, formatted terminal output, a generated report. Reading the code cannot catch layout bugs. Covers printing a real frame, measuring chrome instead of hardcoding it, and asserting on rendered dimensions.
---

# Reviewing rendered UI

**A rendered interface cannot be reviewed by reading its code.** Print a real
frame and look at it.

## The evidence

Three layout bugs shipped invisibly through a test suite whose only assertion was
`View() != ""`:

- A hardcoded `chromeHeight = 9` against real chrome of 5 — and a *different*
  figure per screen, so one tab's list never filled the terminal.
- Every list row two columns too wide, because the `"> "` selection prefix was
  prepended *after* the row had been padded to full width.
- A footer that ran past the terminal edge.

All three were obvious within seconds of printing an actual frame. None of them
were visible in review, and none of them failed a test.

## What to do

**Build a render harness first.** An env-gated test that prints real frames to
stdout costs ten minutes and pays for itself immediately:

```
SHOT=1 go test ./internal/tui/ -run TestRenderFrames -v   # print real frames
SHOT=1 go test ./internal/tui/ -run TestRenderWidths -v   # every screen, overflow check
```

The equivalent elsewhere: a snapshot route that dumps rendered HTML, a
`--render-only` flag, a Playwright screenshot, `console.log` of the composed
string. The point is a human-readable artifact you can *look at*, not a boolean.

**Measure chrome, never assume it.** Compute header/footer height from the
rendered strings (`lipgloss.Height`, `.split("\n").length`, `getBoundingClientRect`)
and re-measure on every state change that alters it. Chrome differs per screen;
a constant will be right for one of them.

**Assert on both dimensions, at several sizes.** Width and height, at 80×24,
120×40, and something deliberately cramped. Overflow is a width bug and a height
bug and they hide each other.

**Compose to a known width, and re-render on resize.** Prefixes, borders and
padding must be accounted for *before* padding to width, not after. Many viewport
widgets do not wrap — content has to be built to width by the caller.

## Sanitize what you render

Anything read off disk or out of user data is attacker-influenced by the time it
reaches the screen. In a terminal, strip control bytes and expand tabs before
rendering. In HTML, use the escaping template engine (`html/template`, not
`text/template`) and pre-compute formatting in code so the template only does
iteration and conditionals. These are the same property in two mediums.
