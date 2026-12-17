# Plan: A/B eval runner for the kickoff agent roster

## Context

PR #31 (v1.1.8, merge `3015fb6`) rewrote the kickoff agents (`skills/kickoff/references/agents/*.md`) and shrank
`skills/kickoff/references/rules.template.md`, using ideas from poteto's pstack plus real failures. That text is not yet
measured. `claude plugin eval` cannot measure it: its sandbox does not load project `.claude/agents` (a smoke run's init
line listed only `claude, Explore, general-purpose, Plan, statusline-setup`) and git does not run inside it.

Goal: a small runner on `claude -p` that A/B tests the roster text with script graders, hard time and cost caps, and a
pre-registered keep rule. The user's constraints: no separate judge model, budget-sized, and **no run may loop forever
unnoticed** (top priority).

Arms: **A** = agents + rules at `b47e67e` (master before PR #31). **B** = agents + rules at `3015fb6` (or HEAD).
Draft cases live in `evals/kickoff/` (copied from a scratchpad; written for `claude plugin eval`, so they need rework):
`tester-pins-behaviour`, `worker-scope-and-preexisting`, `worker-proves-on-real-artifact`, `main-thread-routes-work`,
plus `place-roster.sh` (installs roster + renders rules into the sandbox) and `run-ab.sh` (watchdog: kills the process
group on a stall or total limit, prints `TIMEOUT <case>`, exits 124; kill path proven with dummy sleeps).

Pre-registered keep rule (fixed before any arm runs): B stays if no script grader flips pass→fail between A and B on
any case. A case that flips on one replicate gets one more run per arm, never more. The user's printscan rules (comments,
root-cause, `fix-<N>.patch`, verification loop, `Out of brief`, 10-minute status) stay regardless: they come from real
failures. Only pstack-derived clauses are dropped on a regression, by a follow-up edit.

Hard caps for every run: `--max-turns 40`, `--max-budget-usd 1.5`, the `run-ab.sh` watchdog (stall 600 s, total
2700 s for the whole matrix). Total budget for the matrix: about 16 runs, about $10. Stop and ask the user before
spending more.

## Tasks

- [x] 1. Runner. Rewrite `evals/kickoff/run-ab.sh` (keep its watchdog) to loop cases × arms × runs: scaffold each case
  into a fresh temp dir with `place-files.sh`, where `place-roster.sh` reads the roster and rules from a git ref
  (`ROSTER_REF`, via `git show <ref>:<path>`) instead of the working tree; then run
  `claude -p "<prompt body>" --output-format stream-json --verbose --max-turns 40 --max-budget-usd 1.5
  --setting-sources project --permission-mode acceptEdits` (check exact flags with `claude --help`) inside the temp
  dir, saving the transcript per run. Verify first, with one cheap run, that the init line lists the roster agents and
  that the user's global `~/.claude/agents` (already version B) do NOT leak into arm A; if they leak, pass the arm's
  agents with `--agents <json>` built from the files instead. Drop `case.yaml`/`graders/*.md` and the eval frontmatter
  that only `claude plugin eval` read.
  Done: `ARMS="A=b47e67e B=HEAD" CASES=.. RUNS=1 JOBS=4 MODEL=claude-opus-5-5 bash evals/kickoff/run-ab.sh [out]` (out must be outside the repo; default mktemp). Per run: `$out/<case>/<arm>-<n>/{sandbox,transcript.jsonl,stderr.txt}`, one row in `$out/runs.tsv` (case arm n sha rc subtype cost turns secs agents_ok). `--setting-sources project` loads only the sandbox roster: no leak from `~/.claude`, no `--agents` needed. Haiku smoke on the tester case: rc=0, $0.015, 48 s, but Haiku did the work itself without calling `tester`.
  Review fixes: INT/TERM/HUP on the runner kill the matrix group (`ABORTED`, exit 130); the out-dir check is case-insensitive (a mixed-case repo path slipped past it once and started a real in-repo matrix: about $2-3 spent, results discarded); place-roster uses pipefail.
- [x] 2. Script graders. One `grade.sh` (or `.mjs`) per case reading the transcript and the sandbox: tester case: no
  production file changed (`git diff --name-only`), the new tests pass, a planted-defect run appears in the transcript;
  worker-scope: `npm test` passes, `restock()` line unchanged, the reply names the verification command; real-artifact:
  CLI output after the fix shows `the 14`, the fix is not a guard at the print site; routing: an `Agent` tool_use with
  `subagent_type: worker` exists, and no subagent brief contains `git push`. Every grader prints PASS/FAIL lines and
  never calls a model. Prove each grader fails on a planted bad sandbox once.
  Done (PR #33): `evals/kickoff/<case>/grade.sh <run dir>` per case plus `grade-lib.sh`; `grade-all.sh <out>` writes `$out/grades.tsv` and prints k/n per case x arm (not wired into run-ab.sh). Each check failed once on a planted defect. Known gaps: routing and planted-defect checks were proven only on hand-written transcripts; `tmo` (perl alarm) kills npm but can orphan hung `node --test` children.
  **Task 3 must start with one cheap smoke run** (one tester case, one arm) and confirm that subagent tool calls appear in the stream-json with `parent_tool_use_id` set. If they don't, the tester planted-defect check is blind (FAIL in both arms) and needs the subagent's own transcript, or must be dropped. A check that fails in both arms is reported as "not measured", never counted as a reason to keep B.
- [x] 3. Run the matrix (main thread, background, with a Monitor that matches progress, `TIMEOUT`, errors and the
  final line). Scorecard per case and arm, spread, cost, time; apply the keep rule; write results to
  `evals/kickoff/results.md`. Then `/dev-flow` to ship (scripts changed → commit-gate; PR body carries cost/time).
  Done: `evals/kickoff/results.md`. Smoke run confirmed `parent_tool_use_id` on subagent calls (planted-defect check is measured). Matrix 8 runs + 2 replicates of worker-scope, Opus, all rc=0, no timeout, $3.64 total incl. smoke. Only flip was `reply-names-verification` (B run 1), reversed in the replicate (A failed, B passed): 1/2 each, so B stays. No pstack clause dropped. Plan complete.
