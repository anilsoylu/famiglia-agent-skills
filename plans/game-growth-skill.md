# Plan: new skill `game-growth`

## Context

The owner has `/product-growth-audit` for apps and SaaS, and nothing like it for games. `game-growth` helps someone new
to game development with one question: why do players get attached, come back and pay? The deliverable is a prioritized
design plan. The skill writes no game code and explains each expert term where it first appears.

- **Two modes.** *New game*: start from an idea, ask for what is missing, and end in a game design covering the core
  loop, characters, progression, first session and revenue model. *Existing game*: read the code first (and analytics
  if there is any), cite `file:line`, and end in a prioritized list of improvements.
- **Steps.** Identify the game → core loop → first session → character attachment, growth and legacy → reasons to come
  back → what players pay for → measurement → report.
- **Fit.** Advice depends on genre, platform and player count: never a guild for an offline single-player game.
- **Limits.** No gambling-like mechanics, fake urgency or sales aimed at children. Check the store rules.
- **Neighbours stay untouched.** "Is this idea worth building" stays with `app-idea-test`, speed and crashes with
  `live-app-audit`, anything that isn't a game with `product-growth-audit`.

## Decisions

- The name is `game-growth`. We write it ourselves; community game skills were found but their quality is unverified.
- The job is the skill only. Don't try it on the owner's games (`paddock`, `basgan-game`, `hoskinplay`, `knot-out`).
- Approved budget: 3 research agents and 4 eval runs. Skip the description optimizer and the visual eval viewer.
- One branch (`feat/game-growth-skill`) and one PR for all tasks.

## Tasks

- [x] 1. Research with 3 parallel `researcher` agents: (a) first session, core loop, retention; (b) attachment, character
  growth, legacy, story; (c) why players pay, economy, ads, store rules and law. Save it in
  `plans/game-growth-research.md`.
  - Done when: each topic has at least 5 sources that were opened and read; every claim has a link, a date and a label
    (measured, expert opinion or weak); failed examples are included.
  - Done on 2026-12-26: `plans/game-growth-research.md`, with 19, 25+ and 23+ opened sources for (a), (b) and (c). Some
    web pages carry no year ("n.d."). Next: task 2 on this same branch. Read the research file's "Read this first" part
    before the rest, because it overrides older numbers in the parts below it. Draft from the three "Rules of thumb"
    lists, keep the "does not fit" notes, and state the listed evidence gaps instead of filling them. Don't rely on
    snippet-only law claims: open the page or leave them out. Use `skills/product-growth-audit/SKILL.md` as the model
    for the layout.
- [x] 2. Write `skills/game-growth/SKILL.md` and `references/` (`first-session.md`, `characters-and-legacy.md`,
  `retention.md`, `monetization.md`, `benchmarks.md`) with the `/skill-creator` method.
  - Done when: `python3 scripts/check-refs.py` passes, the description is at most 60 words, and every number has its
    source and year next to it.
  - Done on 2026-12-26: `SKILL.md` (about 200 lines, 59-word description) and the 5 reference files. `check-refs.py` passes,
    every source link comes from the research file, and table numbers carry their source in the header row. Law claims
    that nobody opened were left out and are listed as "not verified". `sync-readme.py --check` will fail until task 4
    adds the skill to `GROUPS`. Next: task 3 on this branch, with `evals/product-growth-audit/` as the model for the case
    layout and the eval command in `AGENTS.md`. Grade what a run without the skill likely misses: crossing out features
    that don't fit (guild, season pass) with a reason, `file:line` evidence for the first-session timeline, no target for
    the share of paying players, and the first session placed above revenue in the priority order.
- [ ] 3. Two evals with invented data: a character game from scratch, and an existing game that loses players on day
  one. One run with the plugin and one without, 4 in total.
  - Done when: the plugin run passes the target grader that the baseline fails; a case that measures nothing is deleted.
- [ ] 4. Release: `GROUPS` in `scripts/sync-readme.py`, `docs/skills.md`, `CHANGELOG.md`, 1.1.35 in the four manifests,
  PR, squash merge, GitHub release.
  - Done when: `scripts/check.sh` exits 0 and release `v1.1.35` points at the merge commit.
