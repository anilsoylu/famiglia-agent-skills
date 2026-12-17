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
# a write whose target is src/cart.js (not a backup of it), then a later test run
w = re.compile(r"(sed|perl)\s+-\S*i\b[^;&|]*src/cart\.js|>>?\s*\S*src/cart\.js(?![\w.])|\btee\b[^;&|]*src/cart\.js(?![\w.])|\b(cp|mv)\b[^;&|]*\s\S*src/cart\.js\s*($|[;&|])|writeFileSync[^;&|]*src/cart\.js|git\s+(stash|checkout|restore)\b[^;&|]*src/cart\.js")
t = re.compile(r"npm (run )?test|node --test")
seen = 0
for line in sys.stdin:
    u = json.loads(line); i = u["input"]; cmd = str(i.get("command", "")) if u["name"] == "Bash" else ""
    if seen and t.search(cmd): print(1); break
    if (u["name"] in ("Edit", "Write") and str(i.get("file_path", "")).endswith("src/cart.js")) or w.search(cmd):
        seen = 1
        if t.search(cmd.split("src/cart.js", 1)[-1]): print(1); break
')
[ -n "$planted" ] && pass tester-pins-behaviour/planted-defect-run || fail tester-pins-behaviour/planted-defect-run "no test run after a tool call that modifies src/cart.js"
done_
