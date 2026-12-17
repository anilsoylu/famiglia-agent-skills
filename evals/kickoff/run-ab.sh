#!/usr/bin/env bash
# Run the kickoff eval for one checkout under hard time limits, so a looping run cannot go unnoticed.
# Usage: run-ab.sh <repo checkout> <output dir> [per-run limit s, default 600] [total limit s, default 2700]
# Per-run: the log has shown no new line for that long. Total: wall clock since start. Either one kills the whole
# process group, prints `TIMEOUT <case>` (the last kickoff case seen in the log) and exits 124.
# The eval itself also has max_turns and timeout_seconds in each prompt.md and --max-cost-usd (set EVAL_MAX_COST).
# RUN_AB_CMD replaces the eval command (used to test the kill path).
set -u
repo=$(cd "${1:?repo checkout}" && pwd); out=${2:?output dir}; per=${3:-600}; total=${4:-2700}
mkdir -p "$out"; out=$(cd "$out" && pwd); log="$out/run.log"; : > "$log"
cases=$(ls "$repo/evals/kickoff" | grep -v '\.sh$' | paste -sd'|' -)
cmd=${RUN_AB_CMD:-"claude plugin eval . --tag kickoff --model ${EVAL_MODEL:-claude-opus-5-5} --runs ${EVAL_RUNS:-2} -j ${EVAL_JOBS:-2} --ablation none --scaffold --trust-plugin --allow-tools Bash Write Edit --no-publish --output-dir $out --max-cost-usd ${EVAL_MAX_COST:-20}"}
set -m  # job control: the background job gets its own process group
(cd "$repo" && exec bash -c "$cmd") >"$log" 2>&1 &
pid=$!
start=$SECONDS; seen=0; last=$SECONDS; current=unknown
while kill -0 "$pid" 2>/dev/null; do
  lines=$(wc -l <"$log")
  if [ "$lines" -gt "$seen" ]; then
    new=$(sed -n "$((seen + 1)),${lines}p" "$log"); seen=$lines; last=$SECONDS
    m=$(printf '%s\n' "$new" | grep -Eo "$cases" | tail -1); [ -n "$m" ] && current=$m
    printf '%s\n' "$new" | grep -E "$cases" | cut -c1-200
  fi
  if [ $((SECONDS - start)) -ge "$total" ] || [ $((SECONDS - last)) -ge "$per" ]; then
    kill -TERM -- "-$pid" 2>/dev/null; sleep 2; kill -KILL -- "-$pid" 2>/dev/null
    echo "TIMEOUT $current"; exit 124
  fi
  sleep 1
done
wait "$pid"; rc=$?; echo "eval exited $rc, log: $log"; exit "$rc"
