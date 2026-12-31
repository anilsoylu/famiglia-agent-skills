# Guide for agents

How to change famiglia without breaking its skills or the skills it bundles.

## What this repo is

A set of agent skills in `skills/<name>/SKILL.md`, following the [Agent Skills spec](https://agentskills.io). No build
step. The repo is also a Claude Code, Codex and Cursor plugin (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`,
`.agents/plugins/`).

Keep every skill portable. Write instructions any agent can follow. Name a tool from one agent only as an example
("ask one question, with AskUserQuestion in Claude Code"), and give the fallback when other agents lack it.

## Two kinds of skill

- **Ours**: `app-idea-test`, `app-shorts`, `bold-store-screenshots`, `ci-speed`, `commit-gate`, `dev-flow`,
  `docker-tune`, `find-state-machines`, `game-growth`, `live-app-audit`, `optimize`, `papercut`,
  `product-growth-audit`, `review`, `seo-agency`, `kickoff`, `suck-codebase`, `ui-flow`, `ultimate-audit`, `verify`. Edit them directly. Keep their descriptions short, because every
  description is read in every session (`python3 scripts/skill-size.py` shows the sizes).
- **Vendored**: everything listed in `vendor.json`. These are byte-for-byte copies of upstream, so `npx skills update`
  can replace them without conflict. **Never edit them.** To update one, bump its `ref` (or run `--latest`) and sync.
  If a vendored skill does something we don't want, change our own skill that calls it.

## Commands

```bash
scripts/check.sh                          # every pre-commit check and test; exit 1 if any failed
python3 scripts/sync-vendor.py            # re-copy vendored skills at their pinned refs, refresh vendor.lock.json
python3 scripts/sync-vendor.py --latest   # bump every ref to upstream HEAD, then sync
python3 scripts/sync-vendor.py --check    # exit 1 if a vendored skill drifted from upstream
python3 scripts/vendor-pr.py              # open a PR with the newest vendored skills, from a temporary clone (--dry-run to preview)
python3 scripts/check-refs.py             # frontmatter + spec checks, every file a skill points to exists
python3 scripts/sync-readme.py            # regenerate the skill and credits tables in docs/skills.md (--check to verify)
python3 scripts/skill-stats.py            # per-skill usage, context cost and never-triggered skills from local transcripts
python3 scripts/skill-stats.py --json > a.json; python3 scripts/skill-stats.py --events a.json b.json  # combine machines
python3 scripts/skill-stats.py --weekly --project famiglia  # per-week tokens, cache re-reads, model/agent shares, commits
npx skills add . --list                   # what the Skills CLI sees
claude plugin validate .                  # plugin manifests
```

A new skill goes into `GROUPS` in `scripts/sync-readme.py`, and its third-party license goes in `LICENSES/<repo>/`.

## Evals

Cases live in `evals/<skill>/<case>/`: real failures from past sessions plus routing checks between neighbouring skills.
When a change alters a skill's description or behavior, run only that skill's cases, once before and once after, and
keep the change only if nothing drops (without `--case` it runs everything, which is slow and costly):

```bash
claude plugin eval . --case <case> --model claude-opus-5-6 --scaffold --trust-plugin --allow-tools Bash Write Edit -j 4 --no-publish
```

- Keep a new case only if the baseline (no-plugin) arm fails the grader that targets the skill's behaviour and the
  plugin arm passes it. A case both arms pass measures nothing.
- Read per-case flips, not averages. A single-run drop on one case is noise: rerun only that case.
- Put the eval cost (runs, time, tokens) in the PR body.

## Before you commit

Run `scripts/check.sh`. It runs `sync-vendor.py --check`, `check-refs.py`, `sync-readme.py --check` and the Python
and Node tests, then exits 1 if any failed (about 20 seconds). For our own skills, `check-refs.py` also
requires numbered steps, an `## If something fails` failure → fix table, a description of at most 60 words and a
SKILL.md under 500 lines. Add a `CHANGELOG.md` line for any change in
behavior. Keep the version the same in all four manifests.

## Versions and releases

- A version bump is always a patch bump (1.1.5 → 1.1.6), also for a new skill. A minor or major bump is the owner's call.
- After a PR with a version bump merges, create the GitHub release: tag and title `vX.Y.Z`, on the full SHA of the
  squash-merge commit (`gh release create --target`), with that version's `CHANGELOG.md` entry as notes.

## Writing style

Plain language: the main point first, common words, active voice, short sentences, one term for one thing. Keep exact
commands, paths and identifiers.
