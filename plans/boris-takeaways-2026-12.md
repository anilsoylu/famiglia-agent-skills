# Plan: work Boris Cherny's habits into the famiglia skills

## Context

Boris Cherny (creator of Claude Code) posted how he uses it today, in 12 points
(x.com/bcherny/status/2135821781680509089, 2026-12-23). We compared the points with this repo, the user's global setup
and 30 days of usage.

Scope: only this repo and the skills installed globally from it. No per-project work, so every current and future
project gets the change.

Measured on 2026-12-24:

- Most used famiglia skills over 28 days: `cpr` 128 calls, `review` 81, `dev-flow` 68, `commit-gate` 45.
- 11 of December's 18 papercuts are bugs `commit-gate` passed, mostly flow and state logic; `/review` caught most of
  them later. No step in the flow runs the app.
- Claude Code runs a personal or project skill named `verify` before each commit (docs, "Run your checks before each
  commit"; bundled and plugin skills don't count). A personal skill wins over a project skill with the same name, so
  the global one must read the project's recipe as a file.

## Rules for every task

- One task per session, its own feature branch and PR. The plan mark and note are the PR's last commit.
- Bump the patch version in all four manifests and add a `CHANGELOG.md` entry. After the merge, create GitHub release
  `vX.Y.Z` and update the global install.
- Before each commit: `scripts/check.sh`.
- Evals: at most one case per task, one run before and one after.

## Tasks

- [x] 1. `feat(verify): new skill that runs the change and tries to break it`
  - Done in 1.1.23: `skills/verify` with `scripts/verify-scope.py` (47 checks). Walked by hand in a sample API with a
    real port and git: crash caught, stale mark refused, skip after the commit. The eval case was dropped: Opus 5.6
    finds the bug without the skill too, and the eval sandbox blocks git and ports. In that run the skill saved no
    recipe; the text was tightened after it and no model run has confirmed that yet, so watch the first real use.
    Pending after merge: release v1.1.23, install `verify` globally. Next: task 2 on a new branch; read `dev-flow`
    section 4 and `stages.md` first, and keep `rules.template.md` under `RULES_MAX_BYTES`.
  - Finds the project type (web, API, CLI, Expo/iOS), starts the app, uses the changed behaviour, then tries to break
    it: empty or huge input, a denied permission, the same action twice.
  - Reports what it ran and what it saw. If it couldn't run the app, it gives the error and never says "verified".
  - Saves the steps that worked to the project's `.claude/skills/verify/SKILL.md`.
  - Cheap by default: one line when no code changed, no rerun when nothing changed since the last pass.
  - Headless, `ios-simulator-ops` for simulators, local databases only.
  - Done when: it catches a planted runtime bug in a sample project whose tests pass, and `scripts/check.sh` is green.

- [x] 2. `feat(dev-flow): verify before the commit gate`
  - Done in 1.1.24. Eval `finish-verifies-before-gate`: `verify` called 0/2 before, 2/2 after; a docs-only finish called
    neither `verify` nor `commit-gate` (1 run, case not kept). The three new `commit-gate` checks have had no model run.
    This repo has no saved `verify` recipe on purpose: `npx skills add` could publish `.claude/skills/verify` as a second
    `verify`. Pending after merge: release v1.1.24, global install of `dev-flow`, `commit-gate` and `kickoff`, rerender
    `~/.config/kickoff/rules.md`. Next: task 3 on a new branch; `rules.template.md` is exactly at `RULES_MAX_BYTES`, and
    the `dev-flow` description at its 60-word limit, so any addition there needs a cut.
  - `dev-flow`: `verify` → `commit-gate` → commit → PR → `/review`. One line in kickoff's `rules.template.md`.
  - `commit-gate` step 3, three checks from papercuts: a root process writing to a fixed `/tmp` path, a changed build
    cache config, an allowlist built from runtime data.
  - Done when: a dev-flow finish on a code diff runs `verify` first, a docs-only diff doesn't, `scripts/check.sh` is
    green.

- [x] 3. `feat(dev-flow): measurable goals and project principles`
  - Done in 1.1.25. Eval `plan-gives-plan-path`, new grader for `Done when:` lines: 0/3 before, 3/3 after, no other grader
    dropped. No model run has read a project's `docs/product.md`, `docs/design.md` or `docs/security.md` yet, and
    kickoff's threat-model question is untried; only its `env-check.sh` line has tests. The user's global `CLAUDE.md` has
    the `Done when:` rule. Pending after merge: release v1.1.25, global install of `dev-flow`, `commit-gate`, `review` and
    `kickoff`, copy `reviewer.md` to `~/.claude/agents/`. This was the plan's last task.
  - `dev-flow` plan stage and the user's global `CLAUDE.md`: every plan task gets a measurable `Done when:` line.
  - `dev-flow`, `commit-gate` and `reviewer` read `docs/product.md`, `docs/design.md` and `docs/security.md` when they
    exist.
  - `kickoff`: no threat model in the project → ask once, write a short one only on yes.
  - Done when: each file's reader names it in its steps, `scripts/check.sh` is green, and the installed `reviewer.md`
    matches the repo's.

## Decided against

- Projects and cloud sessions: `~/.claude` skills don't load there, test databases are on Tailscale and simulators on
  the Mac.
- Weekly scheduled task: it draws on the subscription's usage limit.
- Remote Control on the Linux PC: the Mac stays on anyway.
- Work in single project repos.
