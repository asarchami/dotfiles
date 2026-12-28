#!/usr/bin/env bash
#
# Gate Wave 0 before fanning agents out.
#
# The failure this prevents: agents starting from a tree that is already red.
# They cannot distinguish their breakage from yours, so they either "fix" your
# unrelated failure or report success against a broken baseline — and you cannot
# tell which until you merge.
#
#   preflight.sh              # check and report
#   preflight.sh --quiet      # one line, for scripting
#
# Detects the toolchain from what is in the directory. Exit: 0 ready, 1 not.

set -uo pipefail

QUIET=0
[[ "${1:-}" == "--quiet" ]] && QUIET=1
say() { [[ $QUIET -eq 1 ]] || printf '%s\n' "$*"; }

problems=()
ran_any=0

check() { # check <label> <command...>
  local label="$1"; shift
  ran_any=1
  if out=$("$@" 2>&1); then
    say "  ✓ $label"
  else
    problems+=("$label")
    say "  ✗ $label"
    [[ $QUIET -eq 1 ]] || printf '%s\n' "$out" | head -15 | sed 's/^/      /'
  fi
}

say "── working tree ──────────────────────────────────────────"
if git rev-parse --git-dir >/dev/null 2>&1; then
  if [[ -n "$(git status --porcelain)" ]]; then
    # Not fatal, but it means you will not be able to tell agent changes from
    # your own when reading diffs afterwards — which is the main review tool.
    say "  ! uncommitted changes present"
    say "    commit or stash first, or agent diffs will be mixed with yours:"
    git status --porcelain | head -10 | sed 's/^/      /'
    problems+=("uncommitted changes")
  else
    say "  ✓ tree is clean"
  fi
else
  say "  · not a git repository (skipping)"
fi

say
say "── toolchain ─────────────────────────────────────────────"

if [[ -f go.mod ]]; then
  say "  detected: Go"
  check "build"  go build ./...
  check "vet"    go vet ./...
  check "test"   go test ./...
  if [[ -n "$(gofmt -l . 2>/dev/null)" ]]; then
    problems+=("gofmt"); say "  ✗ gofmt"; gofmt -l . | sed 's/^/      /'
  else
    say "  ✓ gofmt"
  fi
fi

if [[ -f package.json ]]; then
  say "  detected: Node"
  has() { node -e "process.exit(require('./package.json').scripts?.['$1']?0:1)" 2>/dev/null; }
  has build && check "build" npm run build --silent
  has lint  && check "lint"  npm run lint  --silent
  has test  && check "test"  npm test --silent
  has typecheck && check "typecheck" npm run typecheck --silent
fi

if [[ -f pyproject.toml || -f requirements.txt ]]; then
  say "  detected: Python"
  command -v ruff  >/dev/null && check "ruff"  ruff check .
  command -v mypy  >/dev/null && check "mypy"  mypy .
  command -v pytest >/dev/null && check "pytest" pytest -q
fi

if [[ -f Cargo.toml ]]; then
  say "  detected: Rust"
  check "build"  cargo build --quiet
  check "clippy" cargo clippy --quiet -- -D warnings
  check "test"   cargo test --quiet
fi

if [[ $ran_any -eq 0 ]]; then
  say "  · no recognized toolchain — verify the build yourself before fanning out"
fi

say
if [[ ${#problems[@]} -eq 0 ]]; then
  if [[ $QUIET -eq 1 ]]; then echo "preflight READY"; else
    say "READY — agents will inherit a green tree."
    say ""
    say "Next: check-overlap.sh to confirm no two agents claim the same file."
  fi
  exit 0
fi

if [[ $QUIET -eq 1 ]]; then
  echo "preflight NOT READY: ${problems[*]}"
else
  say "NOT READY — fix these before Wave 1: ${problems[*]}"
  say ""
  say "An agent cannot tell your breakage from its own."
fi
exit 1
