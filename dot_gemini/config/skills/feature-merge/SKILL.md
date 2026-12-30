---
name: feature-merge
description: >
  Ship a finished feature branch end to end, leaving a full audit trail: commit
  the remaining work, push, open a PR, approve it, merge it into main, switch to
  main, pull, and clean up the feature branch. Use when the user says "merge the
  feature", "ship it", "land this", "open a PR and merge", "finish the feature",
  or asks to take feat/<feature> to main.
---

# Feature merge

Take `feat/<feature>` from its last commit to merged on `main`, with every step
recorded on GitHub (commits, PR, review, merge) so the feature can be traced
later. Stop and report at the first failure. Never work around a block: no
`--admin`, no `--force`, no skipping checks, no editing branch protection.

## 1. Preflight

1. `git branch --show-current` must be `feat/<feature>`. On `main` or any other
   branch: stop and ask with `ask_question`. The base is `main`.
2. `gh auth status` must pass and `origin` must be a GitHub remote. If not,
   stop and tell the user.
3. Read `docs/<feature>/tasks.md` if it exists, for the PR body (step 3). Do not
   edit docs here.

## 2. Commit

1. `git status --short`. Dirty tree: stage only files that belong to the
   feature, never build output, caches, editor files or anything secret-looking.
   Write the message in Conventional Commits format, `type(scope): subject`, so
   commitlint passes. Several unrelated changes mean several commits.
2. Clean tree: nothing to commit, move on. Never create an empty commit.
3. `git push -u origin HEAD`. This is a normal push. A rejection means the
   remote has commits you lack: stop and report.

## 3. Pull request

1. An open PR for the branch already exists (`gh pr view --json url,state`):
   reuse it. Never open a second one.
2. Otherwise `gh pr create --base main` with:
   - Title: the conventional-commit subject of the feature (what `main` history
     should show), not the branch name.
   - Body: one-paragraph summary, link to `docs/<feature>/`, the task list from
     `tasks.md` with each `Task: <feature>/<id>` trailer found in
     `git log main..HEAD`, and the manual checks still open, if any. The body
     is the trace between the PR and the docs.

## 4. Approve

GitHub refuses `gh pr review --approve` on a PR you authored, which is the
usual case here. Try it anyway, since it works when a second account or bot
runs the session. If it fails because the author is the reviewer, post
`gh pr review --comment --body "Self-review: diff read, gate passed"` instead so
the review step is still on record, and say in the report that no formal
approval was possible. If branch protection requires an approval from someone
else, the merge in step 6 will refuse: stop there and tell the user who needs to
approve. Never bypass it.

## 5. Checks

`gh pr checks --watch --fail-fast`, writing to a file and reading `$?`, never the
end of a pipe. Failing checks: stop and show the failing check names and their
links. No checks configured: say so and continue. Follow the Evidence rules in
`AGENTS.md`.

## 6. Merge

Use a merge commit: `gh pr merge --merge`. It keeps each per-task commit and its
`Task:` trailer on `main`, which is what makes the feature traceable by
`git log --grep '^Task: <feature>/'`. A squash would erase that. Use `--squash`
or `--rebase` only when the user names it, or when the repo allows nothing else
(the error says so). Do not pass `--delete-branch` here: step 8 deletes
branches explicitly so each deletion is verified.

Confirm with `gh pr view --json state,mergeCommit`. State must be `MERGED`.

## 7. Back on main

`git switch main && git pull --ff-only`. A non-fast-forward pull means local
`main` has stray commits: stop and report, never reset it. Check that the merge
commit from step 6 is now in `git log -1`.

## 8. Cleanup

Do these in order, each only for the merged feature branch:

1. Worktree: if `git worktree list` shows one for the branch, remove it with
   `git worktree remove <path>` (no `--force`; a dirty one means stop and
   report).
2. Local branch: `git branch -d feat/<feature>`. Plain `-d` fails when the branch
   is not merged, which is the safety check; never use `-D`.
3. Remote branch: `git push origin --delete feat/<feature>`. Already gone (the
   repo auto-deletes merged branches) is fine.
4. `git fetch --prune`.

## 9. Report

One short block: PR URL, merge commit sha, approval outcome (approved, or
self-review comment and why), what was deleted, current branch and `HEAD`. Add
the trace command `git log --grep '^Task: <feature>/'` so the user can find
the feature's commits on `main`.
