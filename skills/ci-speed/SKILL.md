---
name: ci-speed
description: >-
  Make a repo's CI (hosted or local), deploys, releases and scheduled jobs faster and cheaper without letting them
  lie: audit real runs, aim for 4x, one ranked "CI Win" PR per change. For "CI is slow", "deploys take forever", "cut
  our Actions bill". A red PR check goes to /pr-ready; slow app code to /perf.
argument-hint: "[optional workflow or job to start with]"
---

# CI speed

Make this repo's CI as fast as possible without letting it lie. Two targets, and both count:

- **At least 2x faster, aim for 4x**, on each workflow that costs real time. This holds for a workflow that is already
  inside its budget: tests that take 58 s can still go to 23 s. Stop when the time left is outside your control (a slow
  external site, Apple notarization) or the next change saves less than it costs, and say which one it was.
- **A PR gets its result in under 2 minutes** at the median and under 3 minutes at p95, measured from push to the last
  required check.

If the user named a workflow or job, start there. Otherwise cover every workflow: PR checks, deploys, releases and
scheduled jobs. The biggest win is often outside the PR checks.

## Two rules that outrank speed

1. **The full suite runs before anything reaches the default branch**, in a merge queue (`merge_group` on GitHub
   Actions, merge trains on GitLab). Test selection only narrows PR feedback. If the repo has no merge queue, adding
   one comes before adding selection. Where no merge queue is available (on GitHub: personal repos, and private org
   repos without Enterprise Cloud), keep the full suite on PRs and skip selection, unless the user accepts the
   trade-off: selection on PRs plus the full suite on every push to the default branch, which catches a bad change
   only after it has merged. Put that choice on the "needs you" list.
2. **Never get faster by hiding failures.** No retries, wider timeouts, `continue-on-error`, `|| true`, skipped or
   quarantined tests. A check that needs a retry has a bug: find it. When the repo already has any of these, list each
   one with `file:line` as a bug, and find the cause instead of keeping it. One exception: `continue-on-error` is fine
   on a step that checks nothing and that the result doesn't depend on, such as a chat announcement or a cache download
   whose failure only means the slow path runs. Never on lint, typecheck, tests, build or deploy.

## 1. Audit

Measure before you change anything.

- Run `python3 scripts/ci-audit.py` from this skill's folder (it uses `gh`). First it lists the biggest workflows
  and events of the last 30 days with their runs, runner hours, elapsed hours, billed minutes per runner and cost. Then
  it splits the last 150 PR runs into **waiting** (queued until a runner picks it up), **setup** (checkout, toolchain,
  cache, install) and **running** (the actual work) per job, at p50 and p95, and prints the PR result time.
- For cost, pass `--rate LABEL=USD` for each runner label, from the vendor's current pricing page. Standard GitHub
  runners cost nothing on a public repo, so report only time there.
- Rank the workflows by elapsed hours and by cost, and start at the top. For a workflow that doesn't run on PRs, see its
  jobs with `--workflow deploy.yml --event push` (or `schedule`, `release`). `--help` has the other options.
- **Local CI** (a script such as `bun run ci`, or a pre-push hook, instead of hosted runners): GitHub has no history of
  it. `python3 scripts/ci-audit.py --local` reports the runs that `scripts/ci-time.py` recorded in this clone. With no
  records yet, add the timer as the first PR (`references/tools.md#local-ci-times`), run the local CI three times for a
  first baseline, and go on from there. The budgets and both targets hold for local CI too. It has no queue and no
  runner bill, so leave those out.
- No `gh`, no remote or no run history: say so plainly and don't invent p50/p95 numbers. Time each step once locally,
  label those numbers as estimates, and say that real numbers need run history.
- Fix the biggest bucket first. It is rarely the tests, so don't spend time deleting them.

## 2. Budgets

Hit these budgets in order of the audit's biggest bucket. `references/tools.md` has the setup, the checks and the
known gaps for every default tool below. Read the section for a tool before you switch to it.

| Stage | Budget | Default |
|---|---|---|
| Waiting | under 10 s | Every job on fast hosted runners (Blacksmith for GitHub Actions), even the 5-second ones: a 5-second job that queues 10 minutes is a 10-minute job. Cancel a branch's in-progress run when a new commit lands. |
| Setup | under 30 s | PR cache hits above 95%, by seeding caches from the default branch. Cache `node_modules` itself, not just the package cache. Clone no more than the job needs: blobless (`filter: blob:none`) where a tool needs the merge base, `fetch-depth: 1` or `2` elsewhere. |
| Lint | under 5 s | oxlint with every rule you can turn on. Delete ESLint. |
| Typecheck | under 5 s | `bun check`. Fall back to TypeScript 7 `tsc` if it can't check this repo. tsrs locally. |
| Format | — | oxfmt. Delete Prettier. |
| Install and scripts | — | bun. Delete npm, yarn or pnpm. |
| Tests | under 60 s per shard | Stop reloading the app per test file (Vitest `isolate: false`), reset state after every file, and write the cleanup rules into the repo's `AGENTS.md`. Run in random order to flush out leaks. Shard by recorded duration onto 8-core machines, each shard with its own database. Buy cores before shards, and match concurrency to cores. |
| Shape | — | Lint, typecheck, build and tests run in parallel. Then move migration checks and other apps' tests out of the slowest job into their own. |
| Selection | — | On PRs, run only what the diff can reach (`nx affected`, `turbo --affected`). Then check it (step 4). |
| Local | under 9 s | A pre-push hook that runs format, lint and typecheck on changed files. A hook, not a line in `AGENTS.md`, because agents skip steps. |
| Keep it fast | — | Fail any job that exceeds its budget. |

The budget enforcement is what protects every later PR. Without it the gains decay one slow job at a time.

Deploys, releases and scheduled jobs have no fixed budget, only the 2x to 4x target.
`references/tools.md#deploys-releases-and-scheduled-jobs` has what usually works there: reuse Docker layers, build while
the tests run, build shared output once, do repeated lookups once.

## 3. Switching a tool

The tools above are defaults. You need a measured reason to keep an old one. Take anything newer that is faster on
this repo.

Before each switch, run the old and new tool side by side on the whole repo and list everything the new one misses:
rules with no equivalent, errors it doesn't report, files it formats differently. Put that list in the PR. If a gap
matters (an accessibility rule, a type error class), keep the old tool for only that part and say why, with numbers.

Non-JS repos and other CI systems follow the same rules and budgets with that stack's fastest tools.
`references/tools.md` lists the usual equivalents.

## 4. Check the selection

Test selection that misses a change makes CI lie. After you add it, hide a real change from it on purpose: on a
throwaway branch, break behavior through a path the selection could miss (a file read at runtime, a shared config, a
dynamic import, a dependency edge outside the package graph). Confirm CI goes red, not green. If it goes green, widen
the selection or declare the missing dependency, then repeat. Close the throwaway branch when done.

## 5. Deliver

- One small PR per change, with before and after numbers from real CI runs, not from a command you timed by hand.
  Recorded local CI runs are real when local CI is the merge gate: split them at the time of the change's first
  commit (`git log -1 --format=%cI <sha>`), with `--until` for before and `--since` for after. Run the local CI three
  times on the branch, and say which machine it was.
- Every PR description starts with this block:

  ```
  ## CI Win
  - Improvement: <job or workflow> 2m31s → 1m54s (25% less), p50 of <n> runs before and <n> after
  - 30 days: runner hours <h> → <h>, elapsed hours <h> → <h>, cost $<x> → $<y>
  - Risk: low | medium | high. <what could break, and how you would notice>
  ```

  Mark each number that isn't measured on real CI with `(est.)`. Write "needs run history" for one you can't estimate.
  Runner hours (what you pay for) and elapsed hours (how long people wait) are separate, because running jobs in
  parallel cuts the second and can raise the first.
- Risk:
  - **low**: runs the same commands with the same result, and reverting the PR undoes it. Examples: a dependency cache,
    cancelling superseded PR runs, splitting independent jobs.
  - **medium**: changes what runs or on what. Examples: a tool switch, `isolate: false`, sharding, new runners, a new
    Docker base image. Any change to a deploy or release workflow is at least medium.
  - **high**: can let a bad change through or break production. Examples: test selection, removing a check, changing the
    order of a deploy.
  - Where a merge to the default branch deploys by itself, no PR is low.
- Do everything you can without the user first.
- Bring everything that needs an account, a secret or a bigger bill as **one** list, each item with its expected
  monthly cost. Show the math: CI minutes per month × the rate from the vendor's current pricing page.
  With no run history, still list the runner option and give its price per 1,000 minutes instead.
- Don't point `runs-on` at a paid runner label before the account exists. The job would sit in the queue forever.

## 6. Rehearse the PRs together

PRs that are each green can still break each other, and their savings don't add up. With two or more PRs open:

1. **Private repo: ask first.** The rehearsal uses up paid or limited minutes. Say how many it takes (runs × billed
   minutes per run, from the audit) and wait for a yes. On a no, skip this step and mark the total `(est.)`.
2. Merge them all into one throwaway branch and run the full suite there.
3. Run the changed workflows five times and report the median with the range. In a deploy or release, replace the step
   that touches production (the deploy call, the publish, the notarization) with a stub, and say so in the report.
   Never deploy or publish to measure.
4. Delete the throwaway branch.

## 7. Report and ask before merging

Rank the PRs by size of win and risk: big win with low risk first. End every run with this report, in the user's
language but with these headings. Use it with no remote, no PRs or no run history too. Then the table lists the changes
themselves, times are local or reasoned estimates marked `(est.)`, and a cell you can't estimate says "needs run
history". Fill every cell. Only changes that save time or money go in the table. The rest (a time limit, a removed
retry) goes under `also changed`.

```
ci-speed: <repo>
<The total in one or two sentences: "Six PRs take a deploy from 3m38s to 53s (4.1x). Nothing is merged yet.">
<How it was measured: "Median of five rehearsals (41 to 83 s), deploy call stubbed" | local estimate>
<Where 2x was out of reach, and why>

## CI Wins, best first
| # | PR or change | Improvement (before → after) | 30 days (hours, cost) | Risk (low, medium, high) |

also changed:  <change — why — risk>
PR result:     p50 <before> → <after>, p95 <before> → <after>
per bucket:    waiting <b → a>, setup <b → a>, running <b → a>  (p50 / p95)
needs you:     <item — why — expected monthly cost>
new tools miss: <tool — what it misses — kept old tool for it? yes/no>
hiding failures found: <file:line — retry/timeout/skip — cause or status>
```

Then ask once: "Should I merge the low-risk ones (#a, #b)?" Merge nothing before the answer, even where a general rule
says to merge finished work: these PRs change the checks that every later merge relies on. After a yes, merge the
low-risk PRs one at a time, each with green checks, and stop at the first red run on the default branch. The user merges
the medium and high ones or names them.

## If something fails

| Failure | Fix |
|---|---|
| `scripts/ci-audit.py` fails: no `gh`, not logged in, or no remote | Say so, time each step once locally and label those numbers as estimates (step 1). |
| The audit stops with `API rate limit exceeded` | A very busy repo can take over 1,000 of GitHub's 5,000 calls per hour. Wait for the time in the `X-Ratelimit-Reset` header of `gh api -i user` (`gh api rate_limit` can show old numbers), then audit one workflow at a time with `--workflow`. |
| No PR runs in the history (CI runs only on push) | Run `scripts/ci-audit.py --event push`, or `--event ''` for all events, and say which event the numbers come from. |
| The audit says "no rate" for a runner | Pass `--rate LABEL=USD` from the vendor's pricing page. If you can't find the price, report minutes and no cost. |
| The PRs conflict or fail when merged together | Fix the PR that breaks the others, or say in both PRs which one has to merge first. Then rehearse again. |
| `ci-audit.py --local` finds no times | The local CI doesn't run through `scripts/ci-time.py` in this clone, or it ran in another clone. Wire it up as in `references/tools.md#local-ci-times`. |
| The repo has no CI at all | Report it. Adding a first PR workflow is its own PR, measured from its first runs. |
| No merge queue is available | Keep the full suite on PRs, skip selection, and put the trade-off on the "needs you" list (rule 1). |
| The selection check stays green | Widen the selection or declare the missing dependency, then repeat step 4. |
| A faster runner needs an account or a secret | Leave `runs-on` unchanged and put the runner on the "needs you" list with its monthly cost. |

## Don't

- Retry, widen a timeout, skip or quarantine a test to turn a check green.
- Let selection decide what reaches the default branch. The merge queue runs everything.
- Report "faster" without before and after numbers, or present a local estimate as a CI number.
- Switch a tool without the side-by-side comparison.
- Bundle several changes into one PR. A regression must point at one change.
- Deploy, publish or merge to measure a speedup.
