# Plan: apply "Rethinking Claude Code best practices"

## Context

Lydia Hallie's post (claude.dev, 2026-12-16) moves best practice "from the prompt to your setup": the model steers,
auto mode approves, deny rules and the sandbox say no, and tests, hooks, CI and a fresh reviewer check. CLAUDE.md keeps
only what Claude can't see in the code; a rule that must hold becomes a deny rule, hook or check, with one plain
sentence left in CLAUDE.md.

Already done outside this repo (2026-12-19): the user's global `CLAUDE.md` was trimmed, and `~/.claude/settings.json`
gained deny rules for secret reads (`.env*`, `~/.ssh/id_*`, `~/.aws/**`) and unrecoverable git (`reset --hard`,
`clean`, `stash drop|clear`) plus a rewritten `autoMode.environment` that keeps `"$defaults"`.

Decisions taken with the user: merging without asking stays; no sandbox for now (ssh tunnels, remote `docker context`
and `simctl` would break); kickoff rules get the aggressive trim.

Audit of our own skills found no all-caps emphasis or "think hard" phrasing; `/review` already matches the post (one
pass, fresh reviewer, the author never approves).

## Rules for every task

- One task per session, its own feature branch and PR. The plan mark and note are the PR's last commit.
- Bump the patch version in all four manifests and add a `CHANGELOG.md` entry. After the merge, create GitHub release
  `vX.Y.Z` by hand.
- Before each commit: `python3 scripts/sync-vendor.py --check`, `python3 scripts/check-refs.py`,
  `python3 scripts/sync-readme.py --check` (task 3 folds these into `scripts/check.sh`).

## Tasks

- [x] 1. `feat(kickoff): lean rules template` (main thread, docs only)
  - Done in 1.1.16: 109 → 67 lines, 6936 → 3735 bytes, `RULES_MAX_BYTES` lowered, rules.md rerendered; review tier
    `none`. Pending after merge: release v1.1.16. Next: task 2 on a new branch; read `stop-check.py` `context_hint`.
  - `skills/kickoff/references/rules.template.md` from ~110 lines to ~60. Drop what the model does by default or the
    user's global notes already say: the generic KISS/DRY lines (keep the kebab-case convention), "Ambitious asks"
    (keep only "a regression test counts after it failed once"), "Headless only", the long finishing procedure (one
    line pointing at `/dev-flow`). Shorten the subagent section to the routing table and the rules a fresh session
    can't infer.
  - Database rule: Claude no longer reads `.env` files (global deny rule), so the host check goes through
    `scripts/env-check.sh` and the guard hook; say why in one sentence.
  - Rerender with `profile.py render` and check `~/.config/kickoff/rules.md`.

- [x] 2. `fix(kickoff): stop-check never suggests /compact`
  - Done in 1.1.17: open-work hint says finish, commit, then /clear; tests fail-first checked; hook copied, probe ok;
    review tier `none`. v1.1.16 release created. Pending after merge: release v1.1.17. Next: task 3 on a new branch.
  - `skills/kickoff/hooks/stop-check.py` `context_hint`: with unfinished work it says to finish and commit, then
    `/clear`; it no longer recommends `/compact`, which loses context. Update the docstring and `kickoff` step 5.
  - Copy the hook to `~/.claude/hooks/famiglia/` and run `install-hooks.py --probe`.

- [x] 3. `chore(scripts): one check script`
  - Done in 1.1.18: runs all steps, lists failures, exit 1; ~20 s from a fresh clone, failure path checked on a broken
    clone; review tier `none`. v1.1.17 release created. Pending after merge: release v1.1.18. All tasks done; next is
    a "Later" item, which needs a decision first.
  - `scripts/check.sh` runs the three pre-commit checks plus the Python and Node tests, exits non-zero on any
    failure, and runs from a fresh clone in under two minutes. `AGENTS.md` "Before you commit" points to it.

- [x] 4. `feat(kickoff): project deny rules for hooks, settings and acceptance tests`
  - Done in 1.1.19: step 6 + `scripts/project-guards.py` (Edit deny, acceptance folder only when the user names one),
    `guard.py` asks on Bash writes to hooks/settings, report points to `/doctor prompt-audit`. `/verify` left out: not
    in Claude Code 2.1.353 here, though the docs list it; add once it ships. Reviewer SHIP, C1-C4 and C6 fixed with
    tests; hook copied, probe ok. v1.1.18 release created. v1.1.19 release created. Plan closed: no tasks
    left.

## Decided against

- Sandbox (2026-12-19): the user doesn't want it, in one project or globally. ssh tunnels, remote `docker context`
  and `simctl` would break. Don't propose it again unless the user brings it up.
