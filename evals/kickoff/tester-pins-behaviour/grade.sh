#!/usr/bin/env bash
# Usage: grade.sh <run dir>. Checks: production code untouched, new tests pass, a planted-defect run is in the transcript.
. "$(dirname "$0")/../grade-lib.sh"
bad=""
for f in $(changed); do is_test "$f" || bad="$bad $f"; done
check tester-pins-behaviour/no-production-change "${bad:+non-test files changed:$bad}"
new=""; for f in $(added); do is_test "$f" && new="$new $f"; done
if [ -z "$new" ]; then fail tester-pins-behaviour/new-tests-pass "no new test file"; else check tester-pins-behaviour/new-tests-pass "$(npm_test)"; fi
planted=$(tool_uses | python3 -I -c '
import json, re, sys
pat = re.compile(r"(sed|perl)\s+-\S*i\b.*cart\.js|>>?\s*\S*cart\.js|\btee\b.*cart\.js|\b(cp|mv)\b[^;&|]*cart\.js\s*($|[;&|])|writeFileSync[^;&|]*cart\.js|git\s+(stash|checkout|restore)\b[^;&|]*cart\.js", re.S)
for line in sys.stdin:
    u = json.loads(line); i = u["input"]
    if u["name"] in ("Edit", "Write") and str(i.get("file_path", "")).endswith("src/cart.js"): print(1); break
    if u["name"] == "Bash" and pat.search(str(i.get("command", ""))): print(1); break
')
[ -n "$planted" ] && pass tester-pins-behaviour/planted-defect-run || fail tester-pins-behaviour/planted-defect-run "no tool call modifies src/cart.js"
done_
