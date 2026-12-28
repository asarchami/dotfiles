---
name: commit-message
description: Write or improve a commit message following conventional commit standards. Use when committing changes, reviewing commit messages, or when the user asks about commit conventions.
version: 0.1.0
audience:
  - cli
tier: 1
owner: "@moodysanalytics/mdc-builderex"
---

# Commit Message Standards

Write commit messages that follow the [Conventional Commits](https://www.conventionalcommits.org/) specification, enforced by commitlint with `@commitlint/config-conventional`.

## Format

```text
type(scope): subject

body (optional)

footer (optional)
```

## Rules

### Type (required)

Must be one of:

| Type | When to use |
|---|---|
| `feat` | A new feature or capability |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `chore` | Maintenance, dependencies, tooling |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `ci` | CI/CD pipeline changes |
| `test` | Adding or updating tests |
| `plugin` | Claude Code plugin changes |
| `revert` | Reverting a previous commit |

### Scope (recommended)

A short identifier for the area of the codebase. Use the plugin, package, or app name when the change is scoped to one.

- `feat(check-deps): add pypi registry lookup`
- `fix(ci): update checkout action to v6`
- `plugin(code-conventions): add testing section`

Omit the scope only when the change is truly cross-cutting: `docs: update contributing guide`

### Subject (required)

- Use imperative mood: "add feature" not "added feature" or "adds feature"
- Lowercase first letter
- No period at the end
- Keep under 72 characters (type + scope + subject combined)
- Describe **what** changed, not how

### Body (optional)

- Separate from subject with a blank line
- Explain **why** the change was made when the subject alone isn't enough
- Wrap at 100 characters per line

### Breaking changes

Append `!` after the type (or scope) to flag a breaking change:

- `feat!: drop support for Node 16`
- `feat(api)!: change authentication response format`
- `refactor(auth)!: remove legacy token endpoint`

Optionally include a `BREAKING CHANGE:` footer for additional context when the subject alone isn't enough.

### Footer (optional)

- Reference issues: `Closes #42`, `Fixes #17`
- Breaking change details: `BREAKING CHANGE: the /v1/auth endpoint has been removed, use /v2/auth instead`

## Examples

Good:

- `feat(check-deps): add pypi registry lookup`
- `fix: prevent crash when config file is missing`
- `refactor(auth): extract token validation into shared module`
- `feat(api)!: change authentication response format`
- `docs: update contributing guide`
- `chore: bump biome to 2.0`

Bad:

- `updated stuff` — no type, vague subject
- `Fix(Auth): Added new login.` — wrong case, past tense, trailing period
- `feat: add new feature to improve the authentication flow by refactoring the middleware` — too long, describes how instead of what

## Writing a good commit message

1. Start with the right **type** — if you're unsure, `feat` adds something new, `fix` corrects something broken, `refactor` changes structure without changing behavior
2. Pick a **scope** that someone scanning `git log --oneline` would find useful
3. Write the **subject** as if completing the sentence "This commit will..."
4. Add a **body** only when the diff alone doesn't explain the motivation
