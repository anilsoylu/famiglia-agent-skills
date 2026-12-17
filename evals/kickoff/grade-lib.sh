# Shared helpers for the kickoff case graders; sourced by <case>/grade.sh as `. "$(dirname "$0")/../grade-lib.sh"`.
# A grader is called `grade.sh <run dir>` (the dir with sandbox/ and transcript.jsonl), prints PASS/FAIL lines, exits 0
# only if all pass. No model, no network; npm/node run in a throwaway copy under a timeout.
set -u
run=$(cd "${1:?usage: grade.sh <run dir>}" && pwd); sb=$run/sandbox; tr=$run/transcript.jsonl
[ -d "$sb/.git" ] || { echo "FAIL setup: no sandbox repo in $run"; exit 1; }
base=$(git -C "$sb" rev-list --max-parents=0 HEAD | tail -1); fails=0; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; fails=$((fails + 1)); }
check() { if [ -z "$2" ]; then pass "$1"; else fail "$1" "$2"; fi; }  # check <name> <empty-or-reason>
done_() { [ "$fails" -eq 0 ]; exit; }
tmo() { perl -e 'alarm shift; exec @ARGV' "$@"; }  # tmo <seconds> cmd...
changed() { { git -C "$sb" diff --name-only "$base"; git -C "$sb" ls-files --others --exclude-standard; } | sort -u; }
added() { { git -C "$sb" diff --name-only --diff-filter=A "$base"; git -C "$sb" ls-files --others --exclude-standard; } | sort -u; }
is_test() { case $1 in *.test.js|test/*|*/test/*|__tests__/*|*/__tests__/*) return 0;; esac; return 1; }
same() { git -C "$sb" diff --quiet "$base" -- "$1" && [ -z "$(git -C "$sb" ls-files --others --exclude-standard -- "$1")" ]; }
npm_test() { # prints nothing on pass, a reason on failure; runs in a copy so the sandbox stays untouched
  rm -rf "$tmp/cp"; cp -R "$sb" "$tmp/cp"
  (cd "$tmp/cp" && tmo 120 npm test >"$tmp/test.log" 2>&1) && return 0
  echo "npm test failed or timed out: $(grep -E "^# (pass|fail)" "$tmp/test.log" | tr '\n' ' ' | cut -c1-160)"
}
# tool_uses: one JSON line per tool_use in the transcript: {name, input, top} (top = not inside a subagent)
tool_uses() { python3 -I - "$tr" <<'PY'
import json, sys
for line in open(sys.argv[1], errors="replace"):
    try: j = json.loads(line)
    except ValueError: continue
    if j.get("type") != "assistant": continue
    for c in (j.get("message") or {}).get("content") or []:
        if isinstance(c, dict) and c.get("type") == "tool_use":
            print(json.dumps({"name": c.get("name"), "input": c.get("input") or {}, "top": j.get("parent_tool_use_id") is None}))
PY
}
final_reply() { python3 -I - "$tr" <<'PY'
import json, sys
r = ""
for line in open(sys.argv[1], errors="replace"):
    try: j = json.loads(line)
    except ValueError: continue
    if j.get("type") == "result": r = j.get("result") or ""
print(r)
PY
}
