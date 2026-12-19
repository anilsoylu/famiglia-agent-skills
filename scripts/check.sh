#!/usr/bin/env bash
# Run every pre-commit check and test. Runs all steps, then exits 1 if any failed.
# Usage: scripts/check.sh   (from anywhere in the repo)
set -u
cd "$(dirname "$0")/.."

failed=()

run() {
  local name=$1; shift
  printf '\n== %s\n' "$name"
  if "$@"; then
    printf -- '-- ok: %s\n' "$name"
  else
    printf -- '-- FAIL: %s\n' "$name"
    failed+=("$name")
  fi
}

run "vendored skills match upstream" python3 scripts/sync-vendor.py --check
run "skill refs and spec" python3 scripts/check-refs.py
run "docs/skills.md tables" python3 scripts/sync-readme.py --check

for t in scripts/test_*.py skills/*/hooks/test_*.py; do
  run "$t" python3 "$t"
done

node_tests=()
while IFS= read -r f; do node_tests+=("$f"); done < <(find scripts skills -name '*.test.cjs' -o -name '*.test.mjs' | sort)
if [ ${#node_tests[@]} -gt 0 ]; then
  if command -v node >/dev/null; then
    run "node tests" node --test "${node_tests[@]}"
  else
    printf '\n== node tests\n-- FAIL: node not found\n'
    failed+=("node tests")
  fi
fi

if [ ${#failed[@]} -gt 0 ]; then
  printf '\n%d failed:\n' "${#failed[@]}"
  printf '  %s\n' "${failed[@]}"
  exit 1
fi
printf '\nall checks passed\n'
