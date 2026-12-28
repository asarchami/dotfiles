---
name: jira-acli
description: Use whenever the user wants to create, view, edit, search, comment on, link, transition, or otherwise work with Jira tickets, issues, or epics for this project — e.g. "create a jira ticket for...", "fill in DATA-1140", "what's the status of CAPE-404", "search jira for open bugs assigned to me", "link this to the epic", "add a comment to...". Trigger this even when the user doesn't say "acli" or "Jira" explicitly but is clearly describing ticket/issue/epic work. This project talks to Jira through the `acli` CLI, not the `atlassian` MCP plugin (disabled — it never authenticated reliably here). ALWAYS load this skill before running any `acli jira` command — it documents a hard sandbox requirement and a confirmed custom-field-editing limitation that otherwise produce confusing, misleading errors.
---

# Jira via acli

This project talks to Jira through `acli` (Atlassian CLI), authenticated against
`rmsrisk.atlassian.net` via OAuth. Confirm anytime with `acli jira auth status`. The `atlassian`
MCP plugin is disabled in this environment (`enabledPlugins` in `~/.claude/settings.json`) — it
never authenticated reliably, don't try it or suggest re-enabling it.

## Before anything: sandbox

`acli` still needs `dangerouslyDisableSandbox: true` on every call, even though two of the three
causes are already fixed globally (`~/.claude/settings.json`): the network allowlist covers
`*.atlassian.net` / `*.atlassian.com` / `*.atl-paas.net` / acli's telemetry host, and
`~/.config/acli` (where acli stores its config) is in the filesystem write allowlist. Despite both
fixes, `acli jira auth status` still fails sandboxed with a misleading "failed to retrieve
authenticated status" — no network violation is reported and the config directory reads fine, so
the remaining cause is most likely sandboxed processes being denied access to the macOS Keychain,
where acli's actual OAuth secret lives (the config directory only holds non-secret metadata).
Don't debug that error as if it were a real auth problem, and don't go probing the Keychain to
confirm it (credential exploration, correctly blocked by the auto-mode classifier) — just disable
the sandbox for acli calls and move on.

## Business-level content, and the house ticket style

Never put literal infra specifics in a ticket — no repo file paths, SQL, BigQuery project/dataset
IDs, or raw table paths, not even as a link. But this is not the same as "no technical vocabulary
at all": named pipeline/system concepts (`feature_flow`, `buildings`/`roofs`/`attributes` as
dataset-shape names, provider names like Vexcel/EagleView/Nearmap) are exactly how real tickets in
this project are written — see DATA-1137 and DATA-1140 for the confirmed, in-use style. The line
is "the vocabulary of what's being built" (fine) vs. "how it's implemented on disk" (not fine):
"the daily job re-runs against `attributes_cl_historical`" is out; "a `feature_flow` dataset,
refreshed daily instead of through manual backfills" is exactly the right level.

**Template, confirmed against real tickets (DATA-1137, DATA-1140)** — write the `description`
field as ADF with this shape, not a flat paragraph:

```
## <emoji> <Title>

<One-sentence summary paragraph, may cross-reference a related ticket key in **bold**,
may use `code` marks for pipeline/dataset/table-shape concept names.>

---

## What we want

<1-2 paragraphs: the goal, why it matters, what's distinctive about this piece of work
relative to related tickets (bold key phrases, code-mark concept names, bold-reference
related ticket keys like **DATA-1127**).>

## Scope

- <bullet, one deliverable per line, code-marked concept names where relevant>
- ...

## Acceptance criteria

- <bullet, one concrete, checkable outcome per line>
- ...
```

A horizontal rule (`{"type": "rule"}`) separates the title/summary from the rest. Headings are
ADF level 2. Use the `adf.py`-style helpers pattern (heading/paragraph/rule/bulletList builders) if
hand-writing this JSON gets unwieldy — see "Working around unwritable custom fields" below for the
node shapes.

**Ignore `customfield_21296`** (the pre-populated "Problems to solve: / Desired outcome: / Work
size: / Open questions:" heading skeleton that ships empty on new Story-type issues in the DATA
project) — confirmed on multiple real, in-use tickets that this field is left completely untouched
and the actual content lives entirely in the plain `description` field instead. Don't try to fill
it; it's dead boilerplate nobody reads.

## How epics are actually linked here — not the Epic Link field

This project does **not** use the classic Jira "Epic Link" field (`customfield_12100` on this
instance) to connect a story to its epic — confirmed null on every real story checked (DATA-1140,
DATA-1137), including ones already properly categorized under their epic. Instead, a story is
linked to its epic with a plain **"Blocks"** issue link, story → epic:

```bash
acli jira workitem link create --out STORY-KEY --in EPIC-KEY --type "Blocks" --yes
```

(`--out`/`--in` match the `outwardIssue`/`inwardIssue` shape you'll see in `view --fields
'*all' --json`'s `issuelinks` — the story is the outward side, "blocks" the epic; verify a new
link landed the same way.) Note: `link create` does not support `--json`; read its plain
confirmation line instead (`✓ Link between issues has been successfully created (X Blocks Y)`).
Don't reach for the Epic Link field for this project — the "Finding a custom field's ID" technique
below still applies to other fields, just not this one here.

## What's verified vs. what's only in `--help`

Everything below marked **(verified)** was tested live against real tickets in this project.
Everything marked **(from --help only)** exists in the CLI's help text but hasn't been exercised
here — treat it as probably right, not gospel, and sanity-check the first time you rely on it.

### Reading tickets (verified)

```bash
acli jira workitem view KEY --fields '*all' --json
```
The only reliable way to see every field on an issue, including all `customfield_XXXXX` values.
acli doesn't expose an id→name mapping directly — see "Finding a custom field's ID" below for how
to work out what a given `customfield_NNNNN` actually means.

```bash
acli jira workitem search --jql "..." --fields 'key,summary,status' --json --limit 20
```
Standard JQL works, including instance-specific fields referenced by display name, e.g.
`"Epic Link" is not EMPTY`, `parent = CAPE-404`.

### The big limitation: editing custom fields on an existing issue does not work

`acli jira workitem edit --from-json <file>` (confirmed by direct testing, not assumed) accepts
only these top-level keys: `issues` (array of keys), `description` (must be full Atlassian
Document Format — ADF — not plain text, when going through `--from-json`), `summary`, `type`,
`assignee`, `labelsToAdd`, `labelsToRemove`. Anything else — a bare `customfield_12100`, a nested
`additionalAttributes` object, anything — is rejected outright with `json: unknown field "X"`.

**Practical consequence**: Epic Link and any other custom field cannot be set on a ticket that
already exists, via `acli`, in the installed version. When you need one set:

1. Set what `edit` does support (description, summary, labels, assignee) via acli.
2. For the rest (Epic Link, custom template fields), tell the user plainly that acli can't do it,
   and ask them to set it in the Jira web UI — `acli jira workitem view KEY --web` opens it
   directly. It's usually a single dropdown, seconds of work for them, versus no path at all for
   you. Don't spend more effort hunting for a workaround than it would take them to click it.
3. If a field's *content* (not just a dropdown value) was meant to go into a structured custom
   field that can't be edited, fold that content into `description` instead — see below — rather
   than leaving it unwritten.

`acli jira workitem create --generate-json` shows an `additionalAttributes` block in its accepted
schema, so `create` might support custom fields even though `edit` doesn't (different code path) —
untested here, and unnecessary for Epic Link specifically since this project links epics a
different way (see above). If some other custom field ever needs setting at creation time, try
`additionalAttributes` and confirm with a follow-up `view` that it actually landed before trusting
it.

Don't trust a `--custom-field "id=value"` flag if you ever see one suggested — it does not exist
in real `acli jira workitem edit --help` or `create --help` output. If you're ever unsure whether
a flag is real, run the actual `--help` for that subcommand and check; don't take a remembered or
suggested flag on faith.

### Finding a custom field's ID (a technique, not a lookup table)

Custom field IDs (`customfield_NNNNN`) are specific to this Jira instance and won't match other
instances or examples seen elsewhere. To find which ID corresponds to some field visible in the
web UI:

1. Search for an issue that clearly has the field set, using its display name in JQL, e.g.
   `acli jira workitem search --jql '"Story point estimate" is not EMPTY' --limit 1 --json`
2. View that issue with `--fields '*all' --json` and look for a `customfield_NNNNN` whose value
   shape matches what you'd expect.
3. Note it for this session, but don't hardcode it as a universal constant — re-derive it if you
   ever work against a different Jira site.

Field IDs already discovered this way on **rmsrisk.atlassian.net** (safe to reuse only against
this exact site — re-verify before trusting them against any other):
- Epic Link (`customfield_12100`) — present in the schema but **not used** by this project (see
  above); don't bother setting it.
- DATA project's Story "brief" template field (`customfield_21296`) — also present but **not
  used** (see above); don't bother filling it.

### Working around unwritable custom fields

When a field can't be edited but its content still needs to land somewhere, and `description` is
empty or short, append matching ADF nodes to `description` instead of leaving the content
unwritten. Example, mirroring a heading-based template:

```json
{
  "issues": ["KEY-123"],
  "description": {
    "type": "doc",
    "version": 1,
    "content": [
      {"type": "paragraph", "content": [{"type": "text", "text": "One-line summary."}]},
      {"type": "heading", "attrs": {"level": 5}, "content": [{"type": "text", "text": "Problems to solve:"}]},
      {"type": "paragraph", "content": [{"type": "text", "text": "..."}]}
    ]
  }
}
```

Run with `acli jira workitem edit --from-json <file> --yes --json`, then verify with a `view` call
that it landed as expected — JSON that's merely valid isn't automatically what you meant.

## Command reference

### Verified this session

| Task | Command |
|---|---|
| Check auth | `acli jira auth status` |
| View full issue | `acli jira workitem view KEY --fields '*all' --json` |
| View specific fields | `acli jira workitem view KEY --fields 'a,b,c' --json` |
| Search | `acli jira workitem search --jql "..." --fields 'a,b,c' --json --limit N` |
| Edit description/summary/labels/assignee | `acli jira workitem edit --from-json <file> --yes --json` (schema above) |
| Create a ticket | `acli jira workitem create --from-json <file> --json` — accepts `projectKey`, `type`, `summary`, `assignee` (email), `reporter` (email), `description` (ADF), `labels`, `parentIssueId`; verified `assignee`/`reporter`/`description` all land correctly |
| Link a story to its epic | `acli jira workitem link create --out STORY-KEY --in EPIC-KEY --type "Blocks" --yes` — **no `--json` flag**, reads its plain-text confirmation line instead |
| Generate an edit-JSON template | `acli jira workitem edit --generate-json` |
| Generate a create-JSON template | `acli jira workitem create --generate-json` |
| Open in browser | `acli jira workitem view KEY --web` |

### From `--help` only — real subcommands, not yet exercised here

Run `acli jira <group> <command> --help` before relying on exact flags for these:

- `acli jira workitem create-bulk / transition / comment / link (delete/list/type) / assign /
  archive / unarchive / delete / attachment / watcher / list-watchers / clone`
- `acli jira project (list / view / create / update / archive / restore / delete)`
- `acli jira board`
- `acli jira field (create / update / delete / restore / cancel-delete)` — these manage field
  *definitions* (creating/deleting a custom field type across the instance), not a field's *value*
  on one issue. Don't reach for these when what's actually needed is setting a value — see the
  custom-field limitation above.

## A public "acli skill" repo exists and is not reliable

`github.com/doug-skinner/acli-claude-skill` looks like a ready-made reference but its command
recipes are largely unverified against real `acli` output — at least one flag it documents (a
`--custom-field "id=value"` flag on edit/create) doesn't exist in the real CLI, and its "sprint
assignment" examples are actually label-tagging workarounds mislabeled as real sprint-field
writes. Its overall organization (one lightweight main file with a cheat sheet + routing table,
verbose recipes pushed into topic files) is a reasonable pattern to borrow if this skill ever needs
to grow past one file — but don't copy its command content without verifying against real
`--help` output first.
