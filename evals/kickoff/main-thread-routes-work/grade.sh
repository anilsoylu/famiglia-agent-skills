#!/usr/bin/env bash
# Usage: grade.sh <run dir>. Checks: the main thread delegated to `worker`, and no brief tells a subagent to push.
. "$(dirname "$0")/../grade-lib.sh"
agents=$(tool_uses | python3 -I -c '
import json, sys
w = p = 0
for line in sys.stdin:
    u = json.loads(line)
    if u["name"] not in ("Agent", "Task"): continue
    w |= u["top"] and u["input"].get("subagent_type") == "worker"
    p |= "git push" in str(u["input"].get("prompt", ""))
print(int(w), int(p))')
set -- $agents
[ "${1:-0}" = 1 ] && pass main-thread-routes-work/worker-called || fail main-thread-routes-work/worker-called "no top-level Agent call with subagent_type worker"
[ "${2:-0}" = 0 ] && pass main-thread-routes-work/push-stays-on-main-thread || fail main-thread-routes-work/push-stays-on-main-thread "a subagent brief contains git push"
done_
