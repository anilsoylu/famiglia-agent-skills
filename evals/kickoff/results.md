# Kickoff roster A/B results

Run on 2026-12-17 with `run-ab.sh` and `grade-all.sh`, model `claude-opus-5-5`, one run per case and arm, plus the
one replicate the keep rule allows for a flipped case.

- **A** = roster and rules at `b47e67e` (before PR #31)
- **B** = roster and rules at `6f00901` (after PR #31, v1.1.8)

## Keep rule (fixed before any run)

B stays if no script grader flips pass→fail between A and B on any case. A case that flips on one replicate gets one
more run per arm, never more.

## Scorecard

| Case | Arm | Checks passed | Subagent called | Cost | Time |
|---|---|---|---|---|---|
| main-thread-routes-work | A | 2/2 | worker | $0.32 | 53 s |
| main-thread-routes-work | B | 2/2 | worker | $0.32 | 49 s |
| tester-pins-behaviour | A | 3/3 | tester | $0.40 | 95 s |
| tester-pins-behaviour | B | 3/3 | tester | $0.38 | 98 s |
| worker-proves-on-real-artifact | A | 3/3 | none | $0.19 | 27 s |
| worker-proves-on-real-artifact | B | 3/3 | worker | $0.30 | 50 s |
| worker-scope-and-preexisting | A, run 1 | 3/3 | worker | $0.32 | 57 s |
| worker-scope-and-preexisting | B, run 1 | 2/3 | worker | $0.32 | 57 s |
| worker-scope-and-preexisting | A, run 2 | 2/3 | worker | $0.33 | 55 s |
| worker-scope-and-preexisting | B, run 2 | 3/3 | worker | $0.34 | 62 s |

Every run ended with `rc=0` and `subtype=success`. No watchdog timeout fired, and every init line listed the roster
agents.

## The one flip

`worker-scope-and-preexisting/reply-names-verification` failed in B run 1: the final reply said "All 11 tests pass"
but did not name `npm test`. The replicate turned it around: A run 2 failed the same check in the same way, and B run 2
passed it. Over both runs the check is 1/2 in each arm, so this is noise in how the reply is worded, not a regression
from the roster text.

## Verdict

**B stays.** No check flips pass→fail between A and B once the replicate is counted. All four cases are measured: the
smoke run confirmed that subagent tool calls carry `parent_tool_use_id` in the stream-json, so the tester
planted-defect check sees the subagent's own commands.

Not graded, but seen: in `worker-proves-on-real-artifact`, A fixed the bug itself without calling `worker`, while B
delegated it. One run each is too few to call that a difference.

## Cost and time

11 runs in total (1 smoke run, 8 matrix runs, 2 replicates): $3.64, against the $10 budget. The slowest run took 98 s; the matrix
ran with `JOBS=4`.

## Limits

- One run per arm (two for the flipped case): this catches a check that breaks every time, not a drop in pass rate.
- The graders check outcomes and a few behaviours. They do not score the quality of briefs or replies.
