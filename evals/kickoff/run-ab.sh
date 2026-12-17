#!/usr/bin/env bash
# A/B runner for the kickoff roster: every case x arm x run is one `claude -p` session in a fresh sandbox whose agents
# and rules come from the arm's git ref. Usage: run-ab.sh [out dir]   (default: mktemp -d; must be outside the repo)
# Env: ARMS="A=b47e67e B=HEAD" CASES (default all) RUNS=1 JOBS=4 MODEL STALL=600 TOTAL=2700 CLAUDE_BIN=claude
# Output: $out/runs.tsv (case arm n sha rc subtype cost turns secs agents_ok), $out/run.log, per-run transcript.jsonl.
# Watchdog: the matrix runs in its own process group; when TOTAL seconds pass, or no transcript/log byte arrives for
# STALL seconds, the group gets TERM then KILL, `TIMEOUT <case> <arm>-<n>` is printed per run in flight, exit 124.
# INT/TERM/HUP on the watchdog kill the group the same way, print `ABORTED ...` and exit 130.
set -u
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../.." && pwd)
ARMS=${ARMS:-"A=b47e67e B=HEAD"}; RUNS=${RUNS:-1}; JOBS=${JOBS:-4}; MODEL=${MODEL:-claude-opus-5-5}
STALL=${STALL:-600}; TOTAL=${TOTAL:-2700}; CLAUDE_BIN=${CLAUDE_BIN:-claude}
CASES=${CASES:-$(cd "$here" && ls -d */ | tr -d /)}
out=${1:-$(mktemp -d)}
mkdir -p "$out"; out=$(cd "$out" && pwd)
lc() { printf %s "$1" | tr "[:upper:]" "[:lower:]"; }  # macOS paths are case-insensitive
case "$(lc "$out")/" in "$(lc "$root")"/*)
  rmdir -p "$out" 2>/dev/null; echo "out dir must be outside $root (CLAUDE.md would leak into sandboxes)" >&2; exit 2;; esac
: > "$out/runs.tsv"; : > "$out/run.log"; : > "$out/arms.txt"
arms=""
for a in $ARMS; do
  sha=$(git -C "$root" rev-parse --verify -q "${a#*=}^{commit}") || { echo "bad ref ${a#*=}" >&2; exit 2; }
  echo "${a%%=*} ${a#*=} $sha" >> "$out/arms.txt"; arms="$arms ${a%%=*}=$sha"
done
say() { echo "$*" | tee -a "$out/run.log"; }

run_one() { # case arm sha n
  local c=$1 arm=$2 sha=$3 n=$4 d="$out/$1/$2-$4" t0=$SECONDS rc
  mkdir -p "$d/sandbox"; touch "$d/running"; say "START $c $arm-$n"
  if (cd "$d/sandbox" && ROSTER_REF=$sha bash "$here/$c/place-files.sh") >"$d/place.log" 2>&1; then
    (cd "$d/sandbox" && "$CLAUDE_BIN" -p "$(cat "$here/$c/prompt.md")" --model "$MODEL" --output-format stream-json \
      --verbose --max-turns 40 --max-budget-usd 1.5 --setting-sources project --permission-mode acceptEdits \
      --allowedTools Bash Read Write Edit Glob Grep Agent Skill --no-session-persistence \
      </dev/null >"$d/transcript.jsonl" 2>"$d/stderr.txt")
    rc=$?
  else rc=99; fi
  local secs=$((SECONDS - t0)) info
  info=$(python3 -I - "$d/transcript.jsonl" <<'PY'
import json, sys
sub, cost, turns, ok = "none", 0, 0, 0
for line in open(sys.argv[1], errors="replace"):
    try: j = json.loads(line)
    except ValueError: continue
    if j.get("type") == "system" and j.get("subtype") == "init":
        ok = int({"worker", "tester"} <= set(j.get("agents", [])))
    elif j.get("type") == "result":
        sub, cost, turns = j.get("subtype", "none"), j.get("total_cost_usd", 0), j.get("num_turns", 0)
print(sub, cost, turns, ok)
PY
  ) || info="none 0 0 0"
  set -- $info
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$c" "$arm" "$n" "$sha" "$rc" "$1" "$2" "$3" "$secs" "$4" >> "$out/runs.tsv"
  rm -f "$d/running"; say "DONE $c $arm-$n rc=$rc cost=$2 secs=$secs"
}

matrix() {
  set +m  # runs share the matrix's process group, so one group kill reaches them all
  for c in $CASES; do for a in $arms; do
    n=1; while [ "$n" -le "$RUNS" ]; do
      while [ "$(jobs -r | wc -l)" -ge "$JOBS" ]; do sleep 1; done
      run_one "$c" "${a%%=*}" "${a#*=}" "$n" &
      n=$((n + 1))
    done
  done; done
  wait
  awk -F'\t' '{n++; c+=$7; if ($5 != 0 || $6 != "success") f++} END {printf "MATRIX DONE runs=%d failed=%d cost=$%.2f\n", n, f, c}' "$out/runs.tsv" | tee -a "$out/run.log"
}

size() { find "$out" -type f \( -name transcript.jsonl -o -name run.log \) -exec ls -l {} + | awk '{s += $5} END {print s + 0}'; }

# Kill the matrix group and name every run in flight: `<word> <case> <arm>-<n>` per run.
stop() {
  kill -TERM -- "-$pid" 2>/dev/null; sleep 2; kill -KILL -- "-$pid" 2>/dev/null
  for f in "$out"/*/*/running; do [ -e "$f" ] && say "$1 $(basename "$(dirname "$(dirname "$f")")") $(basename "$(dirname "$f")")"; done
}

set -m  # job control: the background matrix gets its own process group
matrix &
pid=$!
trap 'stop ABORTED; exit 130' INT TERM HUP  # the matrix must not outlive its watchdog
start=$SECONDS; last=$SECONDS; seen=$(size)
while kill -0 "$pid" 2>/dev/null; do
  now=$(size); [ "$now" != "$seen" ] && { seen=$now; last=$SECONDS; }
  if [ $((SECONDS - start)) -ge "$TOTAL" ] || [ $((SECONDS - last)) -ge "$STALL" ]; then
    stop TIMEOUT; exit 124
  fi
  sleep 1
done
wait "$pid"
