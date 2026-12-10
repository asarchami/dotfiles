# Global rules

Apply in every project.

## Feature docs

Every feature gets docs and a `feat/<feature>` branch. The procedure lives in
the `feature-docs` skill.
Always: `docs/README.md` is the index. `docs/<feature>/` holds the docs.
No other docs tree. This rule beats any skill.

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
