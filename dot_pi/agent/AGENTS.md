# Global rules

Apply in every project.

## Project docs

One index + 3 docs per feature.

```text
docs/README.md                   index: feature + status
docs/<feature>/requirements.md   what it does, numbered reqs
docs/<feature>/design.md         how it works
docs/<feature>/tasks.md          order, each task: test step + commit step
```

- First feature -> `docs/initial/`. Never feature docs at `docs/` root.
- No `docs/superpowers/`, no `docs/specs/`, no unrequested docs tree. This rule
  beats any skill.
- Draft feature -> `**Status:** draft` in requirements. Ready -> `**Status:**
  planned` + all 3 docs.
- Number reqs (`R-*`, `N-*`, `NG-*`, `AG-*`, `C-*`, `D-*`, `OQ-*`). Design and
  tasks point to IDs.
- Order: requirements -> design -> tasks. User approves first 2 before tasks.
- Different layout? Ask first.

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
