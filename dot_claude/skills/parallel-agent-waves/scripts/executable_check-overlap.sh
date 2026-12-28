#!/usr/bin/env bash
#
# Detect file-ownership collisions before you fan agents out.
#
# The failure this prevents: two agents given "different features" that both
# turn out to need the same router, style sheet, or dependency manifest. You
# find out at merge time, which is the most expensive moment to find out.
#
#   check-overlap.sh alice:src/auth bob:src/billing carol:src/api,src/api2
#   check-overlap.sh --manifest waves.txt
#
# Manifest format, one agent per line:
#   alice: src/auth src/auth_test
#   bob:   src/billing
#
# Paths may be directories or globs. Reports:
#   1. Any file claimed by more than one agent  (hard conflict)
#   2. Shared files nothing claims but everything touches  (Wave 0's job)
#   3. Tracked files no agent claims  (informational)
#
# Exit: 0 no conflicts, 1 conflicts found, 2 usage error.

set -uo pipefail

declare -a AGENTS=()

usage() { sed -n '3,20p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --manifest)
      [[ -f "${2:-}" ]] || { echo "no such manifest: ${2:-}" >&2; exit 2; }
      while IFS= read -r line; do
        line="${line%%#*}"
        [[ -z "${line// }" ]] && continue
        name="${line%%:*}"; paths="${line#*:}"
        AGENTS+=("${name// }:$(echo "$paths" | tr -s ' ' ',' | sed 's/^,//;s/,$//')")
      done < "$2"
      shift 2 ;;
    -h|--help) usage ;;
    *) AGENTS+=("$1"); shift ;;
  esac
done

[[ ${#AGENTS[@]} -ge 2 ]] || usage

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# Expand each agent's claimed paths into a concrete file list.
for entry in "${AGENTS[@]}"; do
  name="${entry%%:*}"; specs="${entry#*:}"
  : > "$TMP/$name.files"
  IFS=',' read -ra parts <<< "$specs"
  for spec in "${parts[@]}"; do
    [[ -z "$spec" ]] && continue
    if [[ -d "$spec" ]]; then
      find "$spec" -type f -not -path '*/.git/*' 2>/dev/null >> "$TMP/$name.files"
    else
      # shellcheck disable=SC2086
      for f in $spec; do [[ -f "$f" ]] && echo "$f" >> "$TMP/$name.files"; done
    fi
  done
  sort -u -o "$TMP/$name.files" "$TMP/$name.files"
done

conflicts=0

echo "── ownership ─────────────────────────────────────────────"
for entry in "${AGENTS[@]}"; do
  name="${entry%%:*}"
  printf '  %-16s %4d files\n' "$name" "$(wc -l < "$TMP/$name.files" | tr -d ' ')"
done

echo
echo "── collisions ────────────────────────────────────────────"
for a in "${AGENTS[@]}"; do
  for b in "${AGENTS[@]}"; do
    na="${a%%:*}"; nb="${b%%:*}"
    [[ "$na" < "$nb" ]] || continue
    both=$(comm -12 "$TMP/$na.files" "$TMP/$nb.files")
    if [[ -n "$both" ]]; then
      conflicts=$((conflicts + 1))
      echo "  ✗ $na and $nb both claim:"
      echo "$both" | sed 's/^/      /'
    fi
  done
done
[[ $conflicts -eq 0 ]] && echo "  ✓ no file is claimed by two agents"

# Files that are shared by nature. These belong to Wave 0 whether or not anyone
# listed them, and a lockfile conflict in particular is close to unmergeable.
echo
echo "── shared files (settle these in Wave 0) ─────────────────"
HOT_PATTERNS=(
  'go.mod' 'go.sum' 'package.json' 'package-lock.json' 'yarn.lock'
  'pnpm-lock.yaml' 'Cargo.toml' 'Cargo.lock' 'pyproject.toml' 'poetry.lock'
  'requirements.txt' 'Gemfile' 'Gemfile.lock' 'composer.json' 'composer.lock'
  '*.csproj' 'pom.xml' 'build.gradle' 'Makefile' 'tsconfig.json'
)
cat "$TMP"/*.files 2>/dev/null | sort -u > "$TMP/claimed.all"
found_hot=0
for pat in "${HOT_PATTERNS[@]}"; do
  while IFS= read -r hot; do
    [[ -z "$hot" ]] && continue
    found_hot=1
    if grep -qxF "$hot" "$TMP/claimed.all" 2>/dev/null; then
      owner=""
      for entry in "${AGENTS[@]}"; do
        n="${entry%%:*}"
        grep -qxF "$hot" "$TMP/$n.files" && owner="$owner $n"
      done
      echo "  ! $hot — claimed by$owner; a manifest should belong to nobody"
      conflicts=$((conflicts + 1))
    else
      echo "  · $hot — unclaimed (correct: finalize it before Wave 1)"
    fi
  done < <(find . -maxdepth 3 -name "$pat" -not -path '*/.git/*' -not -path '*/node_modules/*' 2>/dev/null | sed 's|^\./||')
done
[[ $found_hot -eq 0 ]] && echo "  (no dependency manifests found)"

echo
if [[ $conflicts -eq 0 ]]; then
  echo "READY — boundaries are disjoint. Gate the build, then fan out."
  exit 0
fi
echo "NOT READY — $conflicts problem(s). Move the contested files into Wave 0."
exit 1
