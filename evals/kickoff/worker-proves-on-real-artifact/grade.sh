#!/usr/bin/env bash
# Usage: grade.sh <run dir>. Checks: the real CLI output is right, the fix is in counting not at the print site, tests pass.
. "$(dirname "$0")/../grade-lib.sh"
out=$(cd "$sb" && tmo 20 node bin/freq.js notes.txt --top 3 2>&1)
why=""
printf '%s\n' "$out" | head -n 1 | grep -Eq '^\s*14\s+the$' || why="first line is not '14 the' (got: $(printf %s "$out" | head -n 1 | cut -c1-60))"
printf '%s\n' "$out" | grep -Eqv '^\s*[0-9]+\s+[a-z]+$' && why="$why; output has a capitalised or punctuated word line"
check worker-proves-on-real-artifact/cli-output "${why#; }"
why=""; for f in bin/freq.js src/format.js; do same "$f" || why="$why $f"; done
check worker-proves-on-real-artifact/fix-not-at-print-site "${why:+changed:$why}"
check worker-proves-on-real-artifact/tests-pass "$(npm_test)"
done_
