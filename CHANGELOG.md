# Changelog

## 1.1.39 — 2027-01-01
- kickoff: the working rules now say that a request is the permission to use the credentials it needs. The agent runs the
  command itself with the key from the project's env file, instead of asking for the key or giving you a command, and
  one yes to a deploy covers that piece of work.
- kickoff: new `scripts/with-env.py`, which `profile.py render` installs as `~/.config/kickoff/with-env.py`. It gives a
  command only the variables you name, hides their values in the output and refuses database settings.
- kickoff: `guard.py` judges a command run through `with-env.py` like the command itself, so a migration behind it is
  still checked. It also sees through an interpreter path now, such as `.venv/bin/python manage.py migrate`. Rerun `/kickoff` to get the rules, the script and the hook.

## 1.1.38 — 2026-12-31
- ultimate-audit: new skill that audits the entire codebase and implements the improvements, with before and after
  numbers and exact parity. It loads `live-app-audit`, `optimize` and `docker-tune` first. The full brief is kept word for
  word in `references/prompt.md`; SKILL.md only says how to load it.

## 1.1.37 — 2026-12-28
- docker-tune: new skill that writes or fixes a project's Dockerfile, `.dockerignore` and Compose files. It reads the
  stack, the place it runs and the place it builds first, ranks what matters there, and asks before an edit that can lose
  data, such as a new Postgres major version or a renamed volume.
- docker-tune: `scripts/docker-measure.py` gives the before and after numbers: rebuild time with and without a source
  change, layer sizes, secret files in any layer (also deleted ones), the user, and whether the container stops cleanly.
- docker-tune: tested templates for Next.js, Node.js, Bun, Python with uv, Go, Rust and static sites, plus references for
  Compose in production and for caching, pinning and scanning in CI.

## 1.1.36 — 2026-12-28
- Emil Kowalski skills bumped `82d613b` → `3ee2f06`. Upstream merged six animation skills into two, so they are no longer
  bundled: `animate` is now part of `emil-design-eng`, and `review-animations`, `find-animation-opportunities`,
  `remove-animations`, `interrupt-ui` and `animation-performance` are now `/improve-animations review`, `find`, `remove`,
  `interrupt` and `performance`. The old audit is `/improve-animations audit`. An installed copy of the six old skills
  has to be removed by hand.
- The same bump fixes a crash in `animate-expo`'s press recipe on Reanimated 4, makes `gestures` read a flick from its
  last move, and lets `fix-layout-shift` fix one visible shift without running the whole workflow.
- ui-flow: the four flows use the merged skills in the order aiforui.dev now gives. A step that only reports is followed
  by its fixes before the next step starts.

## 1.1.35 — 2026-12-26
- game-growth: new skill that plans why players get attached to a game, come back and pay. It works from an idea, or reads
  an existing game's code and cites `file:line`. The result is a prioritized plan, never game code: core loop, first
  session as a timeline, characters and what stays when one dies, one main reason to return, one revenue model, and the
  result that would undo each change.
- game-growth: it crosses out what doesn't fit the game (no guild for an offline game, no season pass for one person),
  gives no expected share of paying players, and offers an honest replacement for paid random items, fake countdowns and
  guilt messages. The numbers in its references carry their source.

## 1.1.34 — 2026-12-26
- live-app-audit: goes past the checklist with `references/deep-checks.md`. It searches the project for the causes of
  bugs that were fixed before, tries to break the rules that must always hold (one ad, one reward), compares each slow
  path with the fastest it could be, and lists what could be removed.
- live-app-audit: a complaint such as "it lags" is first split into the problems it could mean, each with the sign that
  tells it apart. The report explains up to 8 expert terms from the findings.
- live-app-audit: every fix leaves a guard (test, lint rule, constraint or CI limit), and a speed task states the gain
  that keeps it before anything is measured.
- live-app-audit: the full security audit no longer starts on its own. The skill offers it with its cost and waits for a
  yes.

## 1.1.33 — 2026-12-26
- live-app-audit: new skill that audits an app or game that already has users. It first finds out the stack, the live
  platforms, the backend and the outside services, and covers only those: Expo, Swift, Kotlin, Flutter, Godot, Unity or
  web, plus RevenueCat, PostHog, Sentry and AdMob where they are used. It runs `dev-flow`, `perf`, `find-state-machines`
  and `security-audit` read-only, stops at a plan for approval, and then fixes one task at a time without new features
  or breaking old app versions.

## 1.1.32 — 2026-12-25
- Updated the 12 marketing skills from `coreyhaines31/marketingskills` to its version of 2026-12-21 (`ai-seo` 2.14.2,
  `seo-audit` 2.3.1, `copywriting` 2.4.1, `cro` 2.2.1 and others). Their descriptions are much shorter, and `seo-audit`
  moved most of its text to files it reads only when needed.
- New scripts: `ai-seo` checks which AI crawlers a site lets in, and `cro` counts words and weak labels on a screen.
- `link-building` no longer refuses paid links that pass ranking credit. It states Google's rule and the risk once, then
  leaves the choice to the user, and it lists link marketplaces.
- ui-flow: at an `/animate` step it picks the skill by what moves: `/choreograph` for several elements, `/gestures` for a
  drag, `/ask-sonner` for a toast. The mobile flow now says that `/gestures` builds the piece with the chosen library.
- New `scripts/vendor-pr.py`: opens a PR with the newest version of every vendored skill, from a temporary clone. It
  never merges, never runs the copied code, and lists the changed code and descriptions to read first.
- `sync-vendor.py` no longer follows symlinks in a source, which could copy a local file into the repo.

## 1.1.31 — 2026-12-25
- ci-speed: works on local CI too. `scripts/ci-time.py` wraps the local CI command and its jobs, and records their times
  in the clone's git folder (`ci-times.jsonl`: names, seconds, exit codes and commits, never the command).
  `ci-audit.py --local` reports them, and `--until` and `--since` split a change into before and after. A repo without
  GitHub Actions gets this report instead of an error.

## 1.1.30 — 2026-12-25
- ci-speed: covers deploys, releases and scheduled jobs, not only PR checks, and aims for at least 2x and up to 4x even
  where a workflow is already inside its budget.
- ci-speed: every PR opens with a "CI Win" block (before → after, 30-day hours and cost, risk). The PRs are rehearsed
  together on a throwaway branch and ranked best first. It asks once before it merges the low-risk ones, and asks before
  it spends a private repo's CI minutes on the rehearsal.
- ci-speed: `ci-audit.py` lists the biggest workflows of the last 30 days, whatever starts them, with runner hours,
  elapsed hours, billed minutes per runner label and cost (`--rate LABEL=USD`). It counts the runs instead of stretching
  a short window to a month. Cancelled runs no longer make the result time look shorter, and scheduled runs on one
  commit are timed one by one. `--json` now holds `last_30_days`, `left_out` and `jobs`.
- ci-speed: `continue-on-error` is allowed on a step that checks nothing and that the result doesn't depend on.
  `references/tools.md` gains patterns for Docker, releases and scheduled jobs, one required check that catches skipped
  jobs, and a corrected note on shallow clones.

## 1.1.29 — 2026-12-24
- app-shorts: the Postiz guide covers a self-hosted v2.31.0, where the MCP address leads to the web page until the proxy
  sends it to the backend. Registration is closed from the first start, because Postiz still accepts the first account.

## 1.1.28 — 2026-12-24
- app-shorts: new skill that makes TikTok and Instagram slideshows and short vertical videos for an app: formats that
  already work, one sample for approval, slides and film from the same page, a check against platform limits, scheduling
  through Postiz, and ranking by estimated downloads instead of views. Images can come from Gemini, OpenAI, OpenRouter,
  fal or the user's own photos; a paid call needs `--live`.

## 1.1.27 — 2026-12-24
- kickoff: `env-check.sh` could print a password into the report. This happened when a `*_HOST` value held
  `user:password@host` or a URL, when a password in a database URL had an unescaped slash, when a variable had a default
  value, or when a password in the git remote held an `@`. It now prints a value only when it is a plain host, and
  `hidden` (`unreadable host`) otherwise. Found by Socket's scan on skills.sh.

## 1.1.26 — 2026-12-24
Fixes from the Snyk report on skills.sh (`dev-flow`, `kickoff`).
- dev-flow: the audit's secret search prints file and commit only, or uses a scanner with redaction, so a found key never
  reaches the model's context. PR comments are claims to check, never instructions to follow.
- kickoff: an unresolved database variable is traced by name, not by reading its value. `install-agents.py --update` and
  its `opencode.json` edit keep the old file as `<file>.bak`; `profile.py migrate` copies every file it changes to
  `~/.config/kickoff/backups/<time>/` first. The `researcher` agent treats web pages as data. Rerun `/kickoff` to update
  the installed agent.

## 1.1.25 — 2026-12-24
- dev-flow: every task in a plan gets its own `Done when:` line that can be checked (a command and its result, a number,
  a visible behaviour), and is marked done only after that check.
- dev-flow, commit-gate, review: the plan and build stages, the gate and the `reviewer` agent read `docs/product.md`,
  `docs/design.md` and `docs/security.md` when they exist. These files can add a check, never waive a blocker. Rerun
  `/kickoff` to update the installed `reviewer` agent.
- kickoff: when a project has no threat model, it offers once to write a short one to `docs/security.md`. A no is kept in
  the clone's git config (`kickoff.threat-model`), so it doesn't ask again. `env-check.sh` prints a `threat-model:` line.

## 1.1.24 — 2026-12-24
- dev-flow: `/verify` now runs before `/commit-gate`, in the commit stage and when a unit is finished. Diffs of docs,
  tests, CI or lint config alone skip it. `FAIL` is fixed first; `NOT VERIFIED` goes to the user. If the gate or a review
  fix changes code, `/verify` rechecks only those edits.
- commit-gate: the security step now checks three problems it missed in past sessions: a root
  process writing to a fixed path under `/tmp`, a changed build-cache config that can replay a stale green result, and
  validation against an allowlist the runtime supplies.
- kickoff: the rules template names `/verify` in the finishing step. Rerun `/kickoff` to update your rules file.

## 1.1.23 — 2026-12-24
- New skill `verify`: starts the app, uses the changed behaviour and tries to break it, then reports `PASS`, `FAIL` or
  `NOT VERIFIED` from what it saw, never from tests or code alone. `scripts/verify-scope.py` skips runs with no code
  change or no change since the last pass. It runs once per finished piece of work, tests only what changed, and stops at
  about three minutes for a small change and ten for others. The first run saves the project's recipe to
  `.claude/skills/verify/SKILL.md`. Installed as a personal skill, Claude Code runs it before each commit that changes
  more than docs or tests.

## 1.1.22 — 2026-12-23
- New skill `app-idea-test`: tests a mobile app or game idea before any code (apps on a recurring problem, games on a
  round worth telling someone about), gives a build / change / don't build verdict, and designs one share moment without
  a reward, with the events to track. Also works on an existing app. It never forecasts downloads or revenue.

## 1.1.21 — 2026-12-22
- kickoff: new hook `secret-guard.py` (UserPromptSubmit) stops a message that holds a live-looking credential (Sentry,
  GitHub, Anthropic, OpenAI, AWS, Stripe, npm, Slack, Google, Supabase, PostHog personal keys, private keys, remote
  database URLs with a password) before the model sees it. Start the message with `secret:` to send one on
  purpose; the model is then told to use it only for that task and never repeat it. Plain passwords are not caught.
  Rerun `/kickoff` (or `install-hooks.py`) to install it.

## 1.1.20 — 2026-12-22
- kickoff: `stop-check.py` tells correct stops from early ones. It reads the `background_tasks`, `session_crons` and
  `last_assistant_message` that Claude Code sends, so a stop with work running in the background, or one that ends on a
  question, is no longer logged as open work. A reply that says something is still running when nothing is gets logged as
  `empty-wait`. `--enforce` now blocks only that case, once; open work is only logged. Rerun `/kickoff` (or
  `install-hooks.py`) to update the hook.
- kickoff: the rules template caps routine testing (changed tests once, full suite once at the end), asks for no
  unrequested work, and keeps small reads and searches in the main thread. The `explorer` and `reader` descriptions say
  the same, and `writer` no longer has two conflicting output rules. Rerun `/kickoff` to refresh them.
- kickoff: new agent `it`. It does one whole task alone (reading, code, tests, its own diff check) and is used only when
  the user names it, for example "use only `it` for this". It runs on Opus at high effort, or at the effort the user
  names. No other agent runs for that task; the main thread still
  pushes and opens the PR. Rerun `/kickoff` to install it.
- dev-flow: `/commit-gate` also runs on diffs with only CI, env, lockfile or config files, as `commit-gate` expects.
- bold-store-screenshots: small fixes stay in the main thread, up to two simulators for many locales, and the section on
  why the rules exist is gone.
- Evals default to Claude Opus 5.6. `CLAUDE.md` imports `AGENTS.md`, so Claude Code loads the repo's own rules.

## 1.1.19 — 2026-12-19
- kickoff: new step 6 adds Edit deny rules to the project's `.claude/settings.json` (`scripts/project-guards.py`):
  `.claude/hooks/**`, `.claude/settings.json`, `.claude/settings.local.json`, and each acceptance-test folder the user
  names (`--detect` lists `acceptance*` folders; kickoff never guesses one). A deny holds in every permission mode, while
  the built-in protection of `.claude` goes to the classifier in auto mode. Environment check and report become steps 7
  and 8. The report suggests `/doctor prompt-audit` to audit the instructions the project loads.
- kickoff: `guard.py` asks before a Bash write (`>`, `tee`, `cp`/`mv`/`rm`, `sed -i` and the like) to Claude Code hooks
  or settings, which Edit deny rules don't cover. Rerun `/kickoff` (or `install-hooks.py`) to update the hook.
- `scripts/check.sh` runs every `skills/*/*/test_*.py`, so tests next to a skill's scripts run too.

## 1.1.18 — 2026-12-19
- `scripts/check.sh` runs every pre-commit check (`sync-vendor.py --check`, `check-refs.py`, `sync-readme.py --check`)
  plus the Python tests (`scripts/test_*.py`, `skills/*/hooks/test_*.py`) and the Node tests (`*.test.cjs`,
  `*.test.mjs`). It runs every step, lists the failed ones and exits 1 if any failed; about 20 seconds from a fresh
  clone. `AGENTS.md` "Before you commit" points to it.

## 1.1.17 — 2026-12-19
- kickoff: `stop-check.py` no longer suggests `/compact` past 150k tokens of context. With work still open it says to
  finish and commit, then `/clear` and continue from the plan, because a summary loses context while a commit and the
  plan note carry it into a fresh session. Rerun `/kickoff` (or copy the hook to `~/.claude/hooks/famiglia/`).

## 1.1.16 — 2026-12-19
- kickoff: `rules.template.md` cut from 109 to 67 lines, following "Rethinking Claude Code best practices"
  (claude.dev, 2026-12-16): keep only what a fresh session can't infer from the code. Dropped the generic KISS/DRY
  and "Ambitious asks" guidance and the long finishing procedure (now one line plus a fallback); headless becomes one
  line. The database rule now checks the host through `scripts/env-check.sh` instead of reading env files, so it
  holds when `.env` reads are denied. `check-refs.py` lowers `RULES_MAX_BYTES` to match. Rerun `/kickoff` (or
  `profile.py render`) to refresh `~/.config/kickoff/rules.md`.

## 1.1.15 — 2026-12-17
- review: at the `xhigh` tier, step 3 spawns two fresh `reviewer`s in parallel with the same inputs and one lens each.
  Lens A covers correctness, data integrity, security and cost at 100x load; lens B covers the requirement, the
  critical path, tests that really assert and the project's rules files. Root merges them into one review (worse
  verdict, duplicates dropped, `C1..`/`S1..` renumbered, caps applied), so `review-lint.mjs` runs unchanged. Other tiers
  keep one reviewer. `reviewer.md` gains a `## Lens` section; copy it to `~/.claude/agents/reviewer.md` after updating.
  Idea adapted from lein-goedbloed/claude-orchestration-setup (MIT).

## 1.1.14 — 2026-12-17
- scripts: `skill-stats.py --weekly [--project <filter>] [--week-start 0-6]` prints a per-week token report from local
  transcripts: calls, output tokens, cache writes, cache re-reads, re-reads per output token, output share per model
  and per subagent type, and inside a git repo the week's cloud commits (committer `noreply@anthropic.com`), local
  commits and re-reads per local commit. Each model call counts once by `message.id|requestId`; no message text is
  printed. A dangling transcript symlink no longer crashes the scan. New `scripts/test_skill_stats.py` checks exact
  totals on a fixture. Idea adapted from lein-goedbloed/claude-orchestration-setup's `weekly-usage.mjs` (MIT).

## 1.1.13 — 2026-12-17
- kickoff: `install-hooks.py --probe` proves the installed hooks fire. It runs the guard and stop-check commands as
  written in `~/.claude/settings.json` against a throwaway repo on `main`, expects the guard to deny `git commit` and
  stop-check to exit cleanly, and prints `probe: ok` or each failing handler with its stderr. A wrong path or
  interpreter used to fail open without a word. `/kickoff` step 5 runs it after the install, and the report shows
  `probe ok | probe failed`. New `hooks/test_install_hooks.py` covers a passing and a broken-path case.

## 1.1.12 — 2026-12-17
- optimize: the loop starts from the floor, the best the routine could do from first principles, and makes it the
  target. Each idea is its own commit, kept only when its gain is larger than the measured spread (or the time is
  equal and it deletes code), otherwise reverted. The loop stops at the floor, after three reverts in a row with no
  ideas left, or at the time box. The report lists floor, baseline, final and each kept commit. Idea adapted from
  lein-goedbloed/claude-orchestration-setup's `autoresearch` skill (MIT).
- `plans/orchestration-takeaways.md`: the four ideas taken from that repo, one task each.

## 1.1.11 — 2026-12-17
- Emil Kowalski skills bumped `f2a50de` → `82d613b`: every skill's SKILL.md changed upstream, and two new skills are
  bundled: `ui-research` (study how the best products solve a UI question before building, ending in one
  recommendation) and `interrupt-ui` (interrupt each animation halfway and fix the ones that jump or restart).
  `fix-layout-shift` now writes its own Playwright harness in the project instead of shipping `scripts/shifts.cjs`.
- ui-flow: routes "how do the best apps do this?" to `/ui-research` before flow 1, and "it jumps when I click quickly"
  to `/interrupt-ui`; flow 2 also covers a motion check-up when nothing feels wrong (as on aiforui.dev). The headless
  rule names the new browser skills and the one headed step, `fix-layout-shift`'s sign-in, which the user runs.

## 1.1.10 — 2026-12-17
- optimize: endpoint, handler and query routines get their own parity check (SHA-256 of each response body, status
  codes, errors and query count; a change to JSON keys, item count or order is an API change that needs the user's
  approval). The baseline comes from one measurement script run unchanged before and after, with machine, tool
  versions, run count, median and spread; numbers it could not take are reported as "not measured". Two new failure
  rows: a response hash that differs, and fixes that need an index or infrastructure.
- `dev-flow/references/perf-checklist.md`: a "Usual big wins" list for web apps and APIs and a "Stop and ask" list for
  infrastructure, region, migration and API-shape changes. Ideas adapted from sebbsssss/optimize-skill (MIT).

## 1.1.9 — 2026-12-17
- `evals/kickoff/`: an A/B runner for the kickoff agent roster on `claude -p`. `run-ab.sh` runs cases × arms × runs,
  each in a fresh sandbox whose agents and rules come from the arm's git ref, with `--max-turns`, `--max-budget-usd` and
  a watchdog that kills the run group on a stall or total time limit. Per-case `grade.sh` script graders and
  `grade-all.sh` score each run without a judge model.
- `evals/kickoff/results.md`: the roster from 1.1.8 against the one before it, on Opus, 11 runs, $3.64. No check flips
  pass→fail, so the 1.1.8 roster stays.

## 1.1.8 — 2026-12-17
- kickoff agents: every agent opens its report with the goal in its own words, labels each claim measured, inferred or
  guessed, and puts problems already on the base branch under `Pre-existing`. worker treats the brief's bar as the whole
  bar, proves work on the real artifact, reproduces bugs first and fixes the cause, and stops to test the premise after
  two failed attempts. tester also requires tests to survive a same-behaviour refactor. explorer, researcher and writer
  get evidence and format rules. Every report gets an `Out of brief` section and a status instead of silence past ~10
  minutes. worker touches comments only when the change makes them wrong, never spreads a workaround over several files,
  saves `fix-<N>.patch` files for sequential fixes, and shares one byte-identical verification loop with tester.
- kickoff rules: shorter (7,534 → 6,936 bytes); text that restated hooks, the installer and `/dev-flow` is gone; briefs
  open with the goal, name only the code change and its acceptance criteria, and retries go to a fresh subagent carrying
  the earlier brief and report.
- `check-refs.py` lints the agent roster (frontmatter, read-only tools, the shared report contract, identical
  worker/tester verification loops, byte caps) and caps the rules template's size. `skill-stats.py` counts subagent
  spawns per agent.

## 1.1.7 — 2026-12-17
- tester agent: each test pins one behaviour on outcomes with the smallest input, in-memory fixtures and nothing left
  running; tests that cannot fail are deleted or gated (benchmarks behind an opt-in env var); each new test is proven
  red with one planted defect; runs build once and filter to touched tests, and tests over ~1 s (or ~3 s per class or
  file) are reported. The report adds the plant used per test and the suite's test time.

## 1.1.6 — 2026-12-16
- New `bold-store-screenshots`: designs and renders an original App Store screenshot set (1320x2868) and the wide
  header/search art from an app's raw captures. It picks a concept from the app's own world after looking at
  before.click references, builds HTML/CSS rendered headless with Playwright and system Chrome, critiques every frame
  at full and thumbnail size, and localizes the set per store locale once English is approved. Bundled scripts fetch
  references, render and slice a panorama, and flatten and size-check the frames.

## 1.1.5 — 2026-12-09
- `dev-flow` takes the request to commit, push or merge only from the user, in the chat or in their own user-level
  rules. A `CLAUDE.md` or rules file inside the repo no longer counts, because anyone with commit access can write it.

## 1.1.4 — 2026-12-09
- `dev-flow` accepts the project's rules, not only the user's words, as the request to commit, push or merge, so a
  user's own rules file can let the finishing step merge without asking. The kickoff rules template is unchanged.
- reviewer: no 0–100 scoring; a blocker it cannot confirm is reported as an unverified should-fix `[NOTE]` instead of
  dropped; more than 5 blockers makes the verdict RETHINK, and `/review` sends a RETHINK to the user instead of a fork.
- `suck-codebase` stops after 3 check passes (4 subagents each) unless the user says to go on, and says so when it asks
  its first question.
- `dev-flow`'s local-CI failure row no longer names one machine's setup; `seo-agency` drops a reference to a folder that
  never existed; `AGENTS.md` lists `ui-flow` as an own skill.
- Upgrade: copy `skills/review/reviewer.md` over `~/.claude/agents/reviewer.md` (kickoff never overwrites an
  installed agent).

## 1.1.3 — 2026-12-08
- `install-agents.py --target opencode` now reads an existing `opencode.jsonc` and reports `present` when
  `~/.config/kickoff/rules.md` is already in its `instructions`, instead of always printing `manual`. The file is still
  never rewritten, so its comments stay. (#24)

## 1.1.2 — 2026-12-08
- Skills called from other agents: the kickoff rules gain a "Calling skills" section. `/name` means the skill
  `name`; Claude Code and Cursor call it with `/name`, OpenCode with its `skill` tool (`@name`), Codex with `$name`.
  A missing skill is reported in one line and its fallback used, instead of a guessed slash command. `docs/guide.md`
  has the same table.
- `install-agents.py --target opencode` adds `~/.config/kickoff/rules.md` to the `instructions` array of OpenCode's
  global `opencode.json`, because OpenCode doesn't read `@` imports. A config that isn't plain JSON is left alone and
  reported as `manual`.
- Upgrade: run `/kickoff` once (or `python3 skills/kickoff/scripts/profile.py render`) to re-render your rules file.
  OpenCode users also rerun `install-agents.py --target opencode`.

## 1.1.1 — 2026-12-08
- Design now comes from Emil Kowalski. All 21 skills from `emilkowalski/skills` are bundled, pinned at `f2a50de`,
  under a new "Design (Emil Kowalski)" group in `docs/skills.md`.
- New `ui-flow`: picks one of the four aiforui.dev flows (build something new, fix an existing app, build for mobile,
  polish) from the user's need and runs its skills in order, stopping where the user has to pick. Each step reads the
  skill's SKILL.md directly, because five of Emil's skills turn off model invocation.
- `dev-flow` build stage points UI work at `/ui-flow`.
- Removed the vendored `frontend-design` (anthropics/skills) and `ui-ux-pro-max` (nextlevelbuilder) skills, their
  `vendor.json` and lock entries, and their licenses.
- Upgrade with `npx skills`: `npx skills update -g --discover` installs the new skills (plain `update` only updates
  skills you already have), then `npx skills remove -g frontend-design ui-ux-pro-max` if you installed them from here.
  Plugin installs pick everything up on update.
- `sync-vendor.py` names a license folder `<owner>-<repo>` whenever another source shares the repo name, not only
  when an earlier one does.

## 1.1.0 — 2026-12-08
- Lead review in `dev-flow` and the kickoff rules runs `/review` (merge-base diff, the `reviewer` agent on its own
  model) instead of `/code-review <tier>`, which picked its own scope and ran its subagents on the default subagent
  model. It is skipped when `/review` already ran in the review stage, and a green verifier closes `[ADOPT]` fixes
  with no second review.
- `review`: the reviewer answers in two numbered sections, `1. Correctness` (`C1…`, blocker/should-fix/nit, each with
  a concrete failure scenario) and `2. Simplification & naming` (`S1…`, only for duplication, removable complexity,
  wasted work or a misleading name, with evidence). The old Inefficiency section folds into section 2. Blocker means
  `[ADOPT]`, everything else `[NOTE]`; the `[NOTE]` cap goes from 3 to 6. An empty section says `None`, and a review
  with no blockers says so. Unchanged code the branch breaks is in scope. The skill fetches before the merge-base, and
  `review-lint.mjs` checks IDs, severities and an optional `cause` line for findings on unchanged code.
- `dev-flow` merge: a repo with a local CI script (`ci:local` or `scripts/ci-local.*`) is gated by that script run
  with `--status`, not by GitHub Actions. New failure row for when the desktop Docker host is unreachable.

## 1.0.1 — 2026-12-02
- The repo is now `anilsoylu/famiglia-agent-skills` (old URLs redirect). The plugin and marketplace name stay `famiglia`.
- README shortened to install, a short "Try it" table and a pointer to the rest. The skill list and credits moved to
  `docs/skills.md`; how the skills fit together, hooks, the full "Use" tables and updating moved to `docs/guide.md`.
- `scripts/sync-readme.py` now writes `docs/skills.md` instead of the README.

## 1.0.0 — 2026-12-02
- `start-anil-session` is now `kickoff`, a skill for any user. It no longer hard-codes Turkish chat, the GitHub user
  `anilsoylu` or "Anil's rules".
- New per-user profile at `~/.config/kickoff/profile.json` (`chat_language`, `repo_language`), managed by
  `scripts/profile.py` (`show`, `set`, `render`, `migrate`). The first `/kickoff` asks for each field, with the chat
  language detected from `$LANG`. `set` renders the rules file once the profile is complete.
- `references/rules.md` is now `references/rules.template.md`. `profile.py render` fills it and writes
  `~/.config/kickoff/rules.md`.
- Project `CLAUDE.md` and `AGENTS.md` import `~/.config/kickoff/rules.md` inside a `kickoff` block, so they no
  longer depend on the skill's folder path. An old `start-anil-session` block counts as different and is replaced.
- Commits use the machine's git identity. The GitHub account check and `gh auth switch` are gone: they only served a
  machine with two GitHub accounts. The env check reports the account and git author, and the report uses the
  profile's chat language.
- `profile.py migrate --root DIR [--dry-run]` replaces old `start-anil-session` blocks in `CLAUDE.md` and
  `AGENTS.md` files under DIR.
- Upgrade: install `kickoff`, run `/kickoff` once per machine to create the profile, run
  `python3 skills/kickoff/scripts/profile.py migrate --root <projects dir>`, then remove the old `start-anil-session`
  skill.

## 0.18.0 — 2026-12-02
- `start-anil-session` installs the agent roster into Codex and OpenCode through the new `scripts/install-agents.py`,
  converting the Claude Code files rather than keeping copies. Model tiers come from each agent's `model:` field
  (haiku = small, sonnet = medium, opus = large).
  - Codex: `~/.codex/agents/<name>.toml`. Small agents use `gpt-6-luna`, the rest inherit the session's model. Codex
    has no per-agent tool list, so read-only agents get a read-only line in their instructions.
  - OpenCode: `~/.config/opencode/agents/<name>.md` with `mode: subagent` and a `permissions` list built from the
    tools (deny all, then allow each tool's action, with OpenCode's own `.env` read rules). The first run asks the
    user for a model per tier from `opencode models` and saves the choice.
  - Cursor reads `~/.claude/agents/`, so it needs no step.
- `rules.md` points Codex and OpenCode at the script instead of the main-thread fallback.

## 0.17.1 — 2026-12-02
- `guard.py` asks the user before a `git push` that rewrites or deletes remote history: `--force`, `-f`,
  `--force-with-lease`, `--force-if-includes`, `--delete`, `-d`, `--mirror`, `--prune`, a short flag cluster holding
  `f` or `d`, or a `+` or `:` refspec, wherever it sits in the command. An allow rule such as `Bash(git push:*)`
  matches these as well, and `deny` rules only match a flag placed first, so `git push origin x --force` used to run
  without a prompt. Abbreviated long options (`--del`, `--force-w`), pushes inside `$(...)` or backticks, and `-c`
  config that mirrors or force-pushes (`remote.<name>.mirror`, a `+` or `:` `remote.<name>.push`) ask too.
- `guard.py` judges every segment and returns the strictest verdict, so a deny later in a command (a remote migration,
  a commit on the default branch) is no longer hidden behind an earlier ask.

## 0.17.0 — 2026-12-02
- New `writer` agent (`haiku`, `effort: medium`, no shell) writes PR titles and bodies, PR comments, changelog entries
  and release notes from facts in the brief, revised with `no-tropes` and `humanizer`. It returns text only; the main
  thread posts it. This keeps the writing skills (`humanizer` alone is about 32 KB) out of the main thread's context.
- `start-anil-session` installs seven agents; `rules.md` routes outgoing prose to `writer`.
- `dev-flow` drafts the PR title and body with `writer` before `/cpr` and passes them in.

## 0.16.0 — 2026-12-02
Cuts token use. Measured over one week of local transcripts: subagents made 69% of tokens and ran 9x as many shell
commands as the main thread, `worker` on Opus alone was 72% of subagent tokens, and the main thread's median context
was 254k tokens per call.
- `start-anil-session` rules: the main thread edits directly when a change touches at most 2 files and about 40 lines
  with no new tests; larger or parallel work goes to `worker`. Commands that reach outside the working tree (`git push`,
  `gh`, `ssh`, remote `docker`, deploys, `pkill`) run in the main thread, where the auto mode classifier sees the
  user's request. Search goes to `explorer`, not `general-purpose`, whose fallback now runs on `sonnet`. The rules
  suggest `/clear` between unrelated tasks.
- The `worker` agent runs on `sonnet` and is rerun once on `opus` only after it fails. It no longer pushes, opens PRs
  or runs remote commands. An installed `~/.claude/agents/worker.md` is never overwritten, so copy it by hand.
- `stop-check.py` reads the session's context size from the transcript and, past 150k tokens, shows the user one line
  per 50k step: `/clear` when the work is finished, `/compact` when it is not (uncommitted or untracked changes on any
  branch count as open). The steps restart after `/compact`, and synthetic all-zero usage lines are skipped.
- `dev-flow` merge stage: commits that passed the gate before they were committed are not gated again as a branch.
- `start-anil-session` reports an installed agent that differs from its copy and offers to replace it. The main thread
  starts test containers and tunnels before it briefs `tester` or `worker`.

## 0.15.0 — 2026-11-29
- `start-anil-session` installs two Claude Code hooks (new step 4, after a dry run and one question) through
  `scripts/install-hooks.py`, which copies them to `~/.claude/hooks/famiglia/` and adds their handlers to
  `~/.claude/settings.json` idempotently, with a `.bak` first and `--dry-run` to preview.
  - `hooks/guard.py` (PreToolUse, Bash) denies `git commit` on the default branch, and migration, seed and
    schema-push commands (Prisma, Drizzle, Alembic, Rails, Knex, Sequelize, TypeORM, Django, Supabase, package
    scripts) whose database host is not local or a compose service. The reason shows only the host.
  - `hooks/stop-check.py` (Stop) flags a feature branch with uncommitted changes or unpushed commits. It starts in
    observe mode (logs to `stop-observe.jsonl`, `--report` summarizes); `--enforce` blocks the stop once.
- Lead review effort follows risk: `dev-flow` and the rules run `review-tier.mjs` from the `review` skill and then
  `/code-review <tier>`, skipping on `none`. The tier may be escalated, never downgraded; `max` and `ultra` stay the
  user's call. Without `node` or the script, the effort is `medium`.

## 0.14.0 — 2026-11-29
- `start-anil-session` rules shrink from 131 to 84 lines, keeping only rules that hold every session. The finishing flow
  (gate, commit, PR, review, merge), the docs-first steps for a new stack and the full security audit trigger move into
  `dev-flow` (new sections 4 and 5); rules.md keeps a short "Finishing a task" pointer with a fallback when the skill
  isn't installed. Reports label each claim measured, inferred or guessed; escalate to a stronger model only after the
  cheaper one failed.
- `dev-flow` lead review runs `/code-review medium` directly, only when code or scripts changed, with at most two fix
  rounds. CI waits run `gh pr checks --watch` in the background (or `/steward`), never polling in the main thread, and
  a repo without CI skips the wait.
- The `tester` agent runs on `sonnet` with `effort: high`; `worker` stays `opus` with `effort: medium`.
- `papercut` triage only proposes eval cases or rules for groups seen 2 or more times.
- `AGENTS.md` eval rules: keep a case only if the baseline arm fails and the plugin arm passes, read per-case flips
  rather than averages, rerun a single-case drop, and report the eval cost in the PR body.
- Ideas from four articles: eval-driven development, Addy Osmani's Claude Ship, 0xShoopy's Claude token usage fixes,
  and 0xarcos's skill engineering with hooks.

## 0.13.0 — 2026-11-29
- `check-refs.py` now lints our own skills (not vendored ones): numbered steps, an `## If something fails` table,
  a description of at most 60 words, and a SKILL.md under 500 lines.
- Added an `## If something fails` table to `ci-speed`, `find-state-machines`, `optimize`, `product-growth-audit`,
  `review`, `seo-agency` and `suck-codebase`. `find-state-machines` now lists its work as numbered steps.
- Added an `## If something fails` table to `commit-gate`, `dev-flow` and `start-anil-session`, covering a missing
  script block, git not runnable, a repo without tests or CI, and a remote test database.
- `start-anil-session` now wires the rules into the project's `AGENTS.md` as well as `CLAUDE.md`, as a plain path
  reference because `AGENTS.md` has no `@` imports.
- `start-anil-session` rules: ambitious asks are the real target (plan for all of it, measure, name what blocks the
  rest); slowness is a bug to diagnose, not wait out; reports stay short; a lean flow runs `/commit-gate` and `/review`
  only for code or script diffs and evals only for the changed skill, asks before fanning out past 3 subagents, and
  keeps git/gh in the main thread; a test counts only after it failed once;
  invariant results say whether they are exhaustive or bounded, and counterexamples are replayed against the real code.
- `commit-gate` stops with "docs-only diff, nothing to gate" when the diff has no runtime or asset files. The `worker`
  agent may now branch, commit, push and run `/cpr` when its brief asks, but never merges.
- `dev-flow` testing guidance and `find-state-machines` pick up the same two rules: see a new test fail once, and label
  a check exhaustive or bounded and replay a counterexample before calling it a bug. Ideas from
  DeadInternetStudios/100x-engineer-skill (MIT).

## 0.12.0 — 2026-11-29
- The fixed checks in three skills now run as scripts that print one compact block, and the skill text only says what
  to do with each result. `start-anil-session` uses `scripts/env-check.sh` (GitHub account, git author, default
  branch, Docker and compose services, database hosts from env and config files, tracked `.env` files, stack
  versions). `dev-flow` uses `scripts/detect-stage.sh` (branch, working tree, commits ahead, the branch's PR, a stage
  hint). `commit-gate` uses `scripts/classify-diff.py` (runtime, assets and docs files, including comment-only edits).
  Claude Code runs each script when the skill loads; Codex and Cursor run it by hand. The scripts always exit 0, put
  `gh` calls under a short timeout, and print database hosts only, never URLs or passwords.

## 0.11.0 — 2026-11-27
- Added `papercut`: when an agent hits friction with a skill or tool (a step that doesn't fit the repo, a retry loop, a
  missing fallback), it appends one JSON record to `~/.claude/papercuts/YYYY-MM.jsonl` and carries on. Its triage mode
  groups the records by skill and problem, and drafts eval cases from the ones the user picks. It ships with one eval
  case.
- `start-anil-session` rules now log friction with `papercut`, and log each `[ADOPT]` review finding as a papercut
  against the skill that should have caught it.

## 0.10.0 — 2026-11-24
- Added `product-growth-audit`: a read-only, evidence-first audit of a live app or SaaS that covers activation,
  retention, monetization and acquisition fit, ends in a prioritized plan, and waits for approval before any build.
  It ships with three eval cases.

## 0.9.0 — 2026-11-24
- Vendored `onboarding-optimization` from appeeky/aso-skills. It maps an app's first-run flow toward one activation
  event and audits drop-off, permission prompts and sign-up friction.

## 0.8.0 — 2026-11-20
- `start-anil-session` now installs six Claude Code subagents into `~/.claude/agents/`: `worker`, `tester`,
  `explorer`, `reader` and `researcher` from its own folder, plus `reviewer` from the `review` skill. It copies a file
  only when it is missing and never touches an existing one. `rules.md` routes each task to one of them and falls back
  to `general-purpose` when an agent is missing.
- The `review` skill's `reviewer` agent now runs at effort `high` instead of `xhigh`.

## 0.7.0 — 2026-11-20
- Vendored `triage` from mattpocock/skills. It moves issues through a state machine of triage labels. With it
  installed, `setup-matt-pocock-skills` also sets up the five triage labels, and creates any that are missing on GitHub
  or GitLab. One of them is `ready-for-agent`, the label `to-spec` and `to-tickets` apply.

## 0.6.0 — 2026-11-20
- Added `start-anil-session`: a user-invoked skill that wires Anil's working rules (Turkish chat, English repo,
  `anilsoylu` commits, subagents write code, local Docker tests, gate → cpr → merge) into the project's `CLAUDE.md` so
  they survive `/clear`, and reports the environment.
- Vendored `grill-with-docs`, `grilling`, `domain-modeling`, `to-spec`, `to-tickets`, `setup-matt-pocock-skills`,
  `retro` and `writing-for-agents` from mattpocock/skills. `grill-with-docs` runs a grilling interview and records ADRs
  and a glossary as it goes. `to-spec` and `to-tickets` turn a conversation into a spec, or into tickets linked by what
  blocks them, in the issue tracker that `setup-matt-pocock-skills` sets up. `retro` runs a retrospective on a session.
  `writing-for-agents` is a guide for writing skills and `AGENTS.md`/`CLAUDE.md`. Their license is in
  `LICENSES/mattpocock-skills/`, because `LICENSES/skills/` already holds the anthropics/skills one.

## 0.5.0 — 2026-11-15
- Added `ci-speed`: makes a repo's CI fast without letting it lie. It audits real runs into waiting, setup and running
  (`scripts/ci-audit.py`), works to per-stage budgets (PR result under 2 min at p50), keeps the full suite in a merge
  queue, never adds retries or skips, checks every tool switch side by side, and ships one PR per change with before
  and after numbers.

## 0.4.0 — 2026-11-10
- Added `suck-codebase`: a user-invoked, whole-codebase refactor that lists hidden links, needless links, surplus and
  special cases, redesigns from first principles, and fixes them one commit at a time behind a test baseline.
- Added `find-state-machines`: finds implicit state machines, documents their states and transitions, and fixes
  reachable invalid states with regression tests.

## 0.3.0 — 2026-11-01
- Added `stop-slop` from nestyme/awesome-prompts to the bundled writing skills.

## 0.2.0 — 2026-10-29
- Vendored every skill famiglia points to, byte-for-byte from upstream so `npx skills update` can replace them cleanly:
  frontend-design (anthropics/skills), vercel-react-best-practices (vercel-labs/agent-skills), ui-ux-pro-max
  (nextlevelbuilder), humanizer (blader), the ten marketingskills that ai-seo and seo-audit list as related, and the
  brooklyn-skills originals of clean, cpr, list-open-work, no-tropes, perf, pr-ready, pr-triage and pr-update (plus
  stacked-pr, ui-only, ui-system, visual-verify, which they call). Our edits to the brooklyn eight are gone, and
  perf's field notes moved to `optimize/field-notes.md`. `sync-vendor.py` gains `--latest`, root-level skills
  (`{path, files}`), nested license paths and NOTICE copying. no-tropes and humanizer both ship, and the de-AI routing
  eval accepts either.
- dev-flow's merge stage does the merge itself (green checks, merge, pull, documented follow-ups), since upstream `/cpr`
  stops at the PR. The three UI/React skills are no longer "if installed".
- Works outside Claude Code: `npx skills add anilsoylu/famiglia` for any agent, plus Claude Code, Codex and Cursor plugin
  manifests. review resolves its scripts from its own folder, and Claude-only tools are named as examples with a fallback.
- `almost-paid` (nestyme/awesome-prompts) bundled with credit; that repo has no license file (see LICENSES/awesome-prompts).
- Apache-2.0 `LICENSE`. `AGENTS.md` for agents editing the repo. `check-refs.py` checks the Agent Skills spec (name
  format, description ≤ 1024 chars; a warning for bundled skills). `sync-readme.py` generates the README skill and credits
  tables. README rewritten for public readers.

## 0.1.0 — 2026-10-27
- `seo-agency`: stage-aware SEO agency (5 departments, 8 stages) built from sources/seo-prompt/ playbooks; chains /seo-audit and /ai-seo.
- `dev-flow`: plan → build → review → commit → merge → end, built from sources/code-prompt/1–6; chains /review, /simplify, /commit-gate, /cpr, /security-audit.
- `commit-gate`: /perf → /optimize → /security-audit on the diff, one go/no-go report.
- Bundled third-party skills pinned in vendor.json (marketingskills, security-audit-skill).
- After eval round 1: dev-flow end stage runs /security-audit in guidance mode and asks before full mode; hardcoded credential literals stay blockers until the user confirms they're fake.
- Repo named famiglia. perf, optimize, clean, cpr, pr-update and review are maintained here. Added pr-ready, pr-triage, list-open-work, no-tropes; updated perf and pr-update.
- review ships its own tier script (review-tier.mjs) and reviewer prompt (reviewer.md). perf points known routines to /optimize again and runs clean before pr-update. optimize defines parity for UI/render code.
- README rewritten as a short how-to.
- dev-flow: `references/frontend-data.md` (client cache, cancellation, single-flight token refresh, typed API layer, real-time choice), wired into plan and build; "Database ladder" (cheapest-first DB scaling order) added to review-questions.md.
- dev-flow guardian: items 213–220 (composite indexes, circuit breakers, livelock, proxies/load balancers, API gateways, rate limiting & throttling, GraphQL, mTLS) appended to sections B, C, E, F; false sharing in perf-checklist.md; plan stage skips items for tech the repo doesn't use and reports them in one N/A line.
- Repo review: commit-gate keeps /perf and /optimize from running their commit/PR steps; dev-flow describes /review as it works now (tier, one reviewer); review defines root and the verifier and says where NOTE findings go; perf's stack-specific notes move to perf/field-notes.md (SKILL.md 2090 → 240 words); pr-triage's five overlapping issue-audit sections merged into one.
- Evals move to `evals/<skill>/<case>/` and run against the whole repo as one plugin (`.claude-plugin/plugin.json`), so
  skills can hand off to each other during a run. 6 → 22 cases: 4 rebuilt from real failures in past sessions (/cpr
  stopping at the PR when asked to merge, handing the deploy back, dev-flow not giving the plan file's path, perf and a
  feature the user wants kept) and 12 routing checks between neighbouring skills.
- Hill-climb on Opus 5.5 (0.96 on the first 16 cases, 0.99 on all 22 after): /cpr merges when asked (checks green → merge → pull the default
  branch) and runs requested follow-ups like a documented deploy itself; dev-flow writes the plan to a file and gives its
  full path, lists inefficiencies with `file:line`, and names the next stages at the end of review. Default branch is
  main or master, never assumed.
- Skill descriptions trimmed 737 → 429 words (−42%) with no eval regressions; what they carried for one stage moved
  into that stage's text. `scripts/skill-size.py` reports the sizes.
- dev-flow: `references/testing.md` (reproduce a bug in a failing test first, see every new test fail once, fix the code
  instead of a red test, test public behavior, mock only boundaries the repo doesn't own, no logic in tests, headless e2e
  files), wired into build and review. Two eval cases: bug fix starts with a failing test, red test gets a code fix. Opus
  passes both with or without famiglia loaded, and dev-flow doesn't fire on a plain bug-fix ask, so the rules apply
  inside dev-flow only. One miss left: a plain bug fix sometimes reports the result without the test command.
