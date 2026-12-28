---
name: parallel-implementations
description: Run multiple implementations of the same task in parallel, each in its own git worktree. Use when the user asks for N variants, parallel implementations, or to compare approaches side by side.
---

Run N parallel implementations of a task, each in its own git worktree.
Arguments: `[N] [prompt]`.

## Process

1. Parse arguments. If N or the prompt is missing, ask the user. Default N to 3.
2. Check `git status`. If there are uncommitted changes, ask the user whether to
   commit first (a clean checkpoint makes comparison easier).
3. Create one worktree per variant yourself:
   `git worktree add ../<repo>-variant-<i> -b variant/<i>` for i in 1..N.
4. Launch N subagents in one turn with `invoke_subagent` (`TypeName: "self"`, `Model: "flash"`, `Workspace: "inherit"`), one per worktree. Each
   gets the user's task plus: "Work only inside `<worktree path>`. When you are
   done, copy your primary output file(s) back to the main project directory
   with a `-variant-<i>` suffix (for example `dashboard-variant-1.html`). Do not
   commit."
5. As agents finish, report progress. When all are done, list the variant files
   in the main directory. If a subagent fails, report it and continue.
6. If the outputs are HTML, open them in the browser for visual comparison.
   Present a table: files per variant, line counts, notable differences.
7. Ask the user to pick a winner (or none). Rename the winner's files to their
   final names, delete the other variant files, then remove the worktrees and
   branches: `git worktree remove ../<repo>-variant-<i>` and `git branch -D variant/<i>`.

## Rules

- Never let a subagent modify the main directory except to copy its final
  output back.
- Each subagent copies its output back as its final step.
- All variants launch together so they run concurrently.
