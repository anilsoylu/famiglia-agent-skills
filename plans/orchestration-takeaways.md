# Plan: four takeaways from claude-orchestration-setup

## Context

We read `lein-goedbloed/claude-orchestration-setup` (MIT, v1.1.0) and compared it with famiglia's agent system: the
kickoff roster, `/review`, the kickoff hooks, `retro`, `optimize` and `perf`. Four ideas fill gaps we have:

1. **Floor-first optimisation** (their `autoresearch` skill): write the theoretical minimum first and make it the
   target. One change per commit, kept only if it beats the noise; stop after three misses in a row.
2. **Hook probe.** `test_guard.py` unit-tests `guard.py`, but nothing proves the *installed* hook fires. A wrong path
   or interpreter fails open without a word.
3. **Token measurement.** No weekly token view exists. Their `weekly-usage.mjs` reports re-reads per written token,
   share per model and re-reads per commit. `cleanupPeriodDays` is 30 on the user's Mac, so older transcripts vanish.
4. **Two-lens review at xhigh.** Two reviewers in parallel with narrow lenses, only at the `xhigh` tier. Still one
   pass, no rounds.

Not taken: a Haiku searcher (settled by the roster A/B in `evals/kickoff/results.md`), lead chats and an orchestrator
session (the cmux + `/clear` plan flow covers it), the heavy-run memory queue, and their land check.

## Rules for every task

- One task per session, its own feature branch and PR. The plan mark and note are the PR's last commit.
- Bump the patch version in all four manifests and add a `CHANGELOG.md` entry. After the merge, create GitHub release
  `vX.Y.Z` by hand.
- Before each commit: `python3 scripts/sync-vendor.py --check`, `python3 scripts/check-refs.py`,
  `python3 scripts/sync-readme.py --check`.
- Finish with `/dev-flow`: commit, `/cpr`, lead review when runtime code changed, squash merge.

## Tasks

- [x] 1. `feat(optimize): floor-first loop` (main thread, docs only)
  - Done in 1.1.12 (`optimize` steps 2-4 only; `perf` skipped as vendored). Pending after merge: release v1.1.12.
    Next: task 2 on a new branch; read `install-hooks.py` `HANDLERS` and `guard.py`'s stdin contract first.
  - `skills/optimize/SKILL.md`: write the floor before the baseline; one idea per commit with a keep/revert rule and a
    stop rule; the report lists floor, baseline, final and each kept change.
  - `skills/perf` is vendored (`vendor.json`), so it stays untouched; the floor lives in `optimize` only.
  - Description unchanged, so the routing eval `evals/optimize/route-same-output-faster` is skipped (say so in the PR).

- [x] 2. `feat(kickoff): prove installed hooks fire` (worker)
  - Done in 1.1.13 (PR #39; `--probe` + `--settings PATH`, `hooks/test_install_hooks.py`). Pending after merge: release
    v1.1.13. Next: task 3 on a new branch; read `scripts/skill-stats.py` and one transcript's JSONL shape first.
  - `skills/kickoff/scripts/install-hooks.py --probe`: read the guard and stop-check commands as written in
    `~/.claude/settings.json`; in a throwaway git repo on `main`, feed the guard a PreToolUse JSON
    (`tool_name: Bash`, `command: git commit -m probe`, `cwd` = that repo) and expect `permissionDecision: deny`;
    run stop-check the same way and expect exit 0. Print `probe: ok` or the failing handler with its stderr. Remove
    the temp dir. Reuse `HANDLERS` and the existing settings parsing.
  - `skills/kickoff/SKILL.md` step 5: run `--probe` after the install; add `probe ok | probe failed` to the report
    line and a failure-table row.
  - Tests next to `skills/kickoff/hooks/test_guard.py`: one passing case, one broken-path case seen failing once.
  - Verify: `--probe` prints `probe: ok` on this Mac; a settings copy with a wrong path prints the failure.

- [x] 3. `feat(scripts): weekly token report in skill-stats` (worker; main thread changes the setting)
  - Done in 1.1.14 (PR #40; `cleanupPeriodDays` set to 90 by user choice, not 365). Pending after merge: release
    v1.1.14. Open notes C1-C3 in PR #40 (squash merges hide cloud commits). Next: task 4 on a new branch; read
    `skills/review/SKILL.md` step 3, `reviewer.md` and `review-lint.mjs` first.
  - `scripts/skill-stats.py --weekly [--project <filter>] [--week-start 0-6]`: per week, calls, output tokens, cache
    writes, cache re-reads, re-reads per output token, output share per model, output share per subagent type, and
    (inside a git repo) non-merge commits, cloud commits split by committer `noreply@anthropic.com`, and re-reads per
    local commit. Count each model call once by `message.id|requestId`; skip `<synthetic>`; never print message text.
  - `AGENTS.md` Commands block: one line for `--weekly`.
  - Fixture test (two sessions, one duplicated call, one subagent file) with exact totals; plant a dedupe bug once
    and see it fail.
  - Main thread: `cleanupPeriodDays` 30 → 365 in `~/.claude/settings.json`, after showing the diff and asking.
  - Verify: one week's totals match a manual `jq` sum.

- [x] 4. `feat(review): two lenses at xhigh` (worker, then one review eval run)
  - Done in 1.1.15 (main thread, docs only). Eval `route-review-the-branch` 3+3 runs: with 1.00 / without 0.50 before and
    after. Live two-reviewer spawn not run (cost); tier + lint checked by hand. Pending after merge: release v1.1.15 and
    copy `skills/review/reviewer.md` to `~/.claude/agents/reviewer.md`. Plan complete.
  - `skills/review/SKILL.md` step 3: at `xhigh`, two fresh `reviewer`s in parallel with the same inputs plus a lens.
    Lens A: correctness, data integrity, security, cost at 100x load. Lens B: the requirement, the critical path,
    tests that really assert, the project's rules files. Root merges, drops duplicates, renumbers `C1..`/`S1..` so
    `review-lint.mjs` works unchanged. Other tiers keep one reviewer.
  - `skills/review/reviewer.md`: a short "Lens" section. After the merge, copy it to `~/.claude/agents/reviewer.md`.
  - `## Why one pass`: two lenses split one pass; they are not two passes.
  - Eval: one run of `evals/review` before and after; cost in the PR body.
  - Verify: a branch touching `migrations/` spawns two reviewers and the merged findings pass `review-lint.mjs`; a
    `high` branch still spawns one.
