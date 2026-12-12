# Global rules

Apply in every project.

## Feature docs

Every feature gets docs and a branch. The `feature-docs` skill holds the
procedure.
`docs/README.md` is the index. `docs/<feature>/` holds the docs. No other docs
tree. This rule beats any skill.

- Branch `feat/<feature>`, the same name as the docs directory.
- A fix with no new requirement uses `fix/<name>` and gets no feature docs.

## Scope

The task block names the files. Touch those files and nothing else.

- `docs/README.md` is the one shared doc file.
- Never edit another feature folder, and never flip its checkbox.

## Evidence

- Report a state with the command and its output, from this session.
- A doc claim is no proof of code. Read the code, or run the test.
- A child's pass is a claim. Read its diff, and run its test.
- `done` needs a passing test and a closed checklist. Name both.
- A unit test does not close a manual check.

## Ambiguity

An unclear order: ask one question.
An open product question: decide it, and record it in the doc.

## Secrets + personal data

Never write secret or personal datum in repo file. A commit keeps it, delete
does not help.

Banned: API keys, tokens, passwords, private keys, certs, real email/phone/
address/full name, private hostname/IP/account ID, SSH keys, `.env`, shell
history with creds.

- Placeholder instead: `<your-api-key>` or env var.
- Chezmoi template: value from secret store. Not in template.
- Read `git diff` before commit. Look for long random string, prefixes `sk-`,
  `ghp_`, `AKIA`.
- Secret found -> stop, tell user, do not commit.
- Secret in history -> compromised, user rotates.
- Local-only file -> add path to `.gitignore` or `.chezmoiignore`.
