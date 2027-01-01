# How famiglia works

## How the skills fit together

```text
dev-flow: one stage at a time

  plan     risk review, "what if the server dies or scales?",
           a plan file you approve before any code, with a checkable
           "Done when:" line per task
  build    ui-flow (Emil Kowalski's design flows), ui-only,
           vercel-react-best-practices, tests first for bug fixes
  review   inefficiency pass, /review, /simplify
  commit   verify: run the app and try to break the change (code only);
           commit-gate: perf → optimize → security-audit,
           one go/no-go report, never commits; Markdown-only diffs skip it
  merge    /cpr (clean → pr-update), then /review (review-tier.mjs
           picks the tier, none/medium skip it), CI waited on in the
           background or skipped when there is none, then merge;
           pr-ready handles red CI and review threads
  end      production audit + security-audit

seo-agency: strategy → pages → links → technical → AI visibility → weekly loop

  pages          copywriting, schema, programmatic-seo, site-architecture
  technical      seo-audit
  AI visibility  ai-seo
```

Every hand-off has a fallback, so a skill still works when you install it alone.

Three optional files in your project hold its principles: `docs/product.md`, `docs/design.md` and `docs/security.md`.
`dev-flow`, `commit-gate` and the `reviewer` agent read them when they exist. They can add a check, never waive one.
`/kickoff` offers once to write a short threat model to `docs/security.md`.

### Your profile (`kickoff`)

`/kickoff` asks for your profile on first run: chat language and repo language (default English). It detects the
chat language from `$LANG`, and saves your answers to
`~/.config/kickoff/profile.json`. It then fills `skills/kickoff/references/rules.template.md` and writes
`~/.config/kickoff/rules.md`. Project `CLAUDE.md` and `AGENTS.md` files point at that file, not at the skill's folder.
From a clone of the repo, change the profile with `python3 skills/kickoff/scripts/profile.py set key=value` (it rewrites the rules file once
the profile is complete), or delete `profile.json` to be asked again. To move projects that still have an old `start-anil-session` block, run
`python3 skills/kickoff/scripts/profile.py migrate --root <projects dir>` (add `--dry-run` to preview).

### Keys in env files (`with-env.py`)

`/kickoff` also installs `~/.config/kickoff/with-env.py`. The rules tell the agent to use it when a job needs a key from
an env file, so "deploy, the token is in `.env`" works without you pasting the key or running a command yourself:

```bash
python3 ~/.config/kickoff/with-env.py .env --names                    # the names, never a value
python3 ~/.config/kickoff/with-env.py .env API_TOKEN -- ./deploy.sh   # only this variable, hidden in the output
```

It refuses database settings, and `guard.py` judges the command behind it like any other. Best effort: a value the
command encodes first, or one shorter than 6 characters, is not recognised in the output.

### Hooks (Claude Code only)

`kickoff` can install three hooks into `~/.claude/settings.json`. It shows a dry run and asks first, and it
backs up the file before writing:

- `guard.py` (PreToolUse on Bash) denies `git commit` on the default branch, and migration, seed or schema-push
  commands whose database host is not local Docker. When it can't tell the host, it asks you. It also asks before a
  `git push` that forces, deletes or mirrors, wherever the flag sits. It is a tripwire, not a
  sandbox: the real protection is keeping production credentials off your machine.
- `stop-check.py` (Stop) logs unfinished work on a feature branch, and replies that wait for something when nothing is
  running. `stop-check.py --report` summarizes the log. Adding `--enforce` to its handler sends the agent back once for
  such an empty wait; unfinished work is only logged. Past 150k tokens of context it also suggests `/clear` to the user, once per 50k
  step; with work still open it says to finish and commit first. It never suggests `/compact`.
- `secret-guard.py` (UserPromptSubmit) stops a message that holds a known key or token format (GitHub, Sentry, AWS,
  Stripe and others) before the model sees it. Start the message with `secret:` to send one on purpose.

```bash
python3 skills/kickoff/scripts/install-hooks.py --dry-run   # see what it adds
python3 skills/kickoff/scripts/install-hooks.py             # install
```

### Feedback loop

- `papercut` logs friction an agent hits with a skill or tool to `~/.claude/papercuts/`. `papercut triage` groups the
  records and turns groups seen two or more times into eval cases.
- `python3 scripts/skill-stats.py` reads local Claude Code transcripts and reports per-skill calls, who chose the skill
  (you or the agent), context cost, errors, and the skills that never fired.

## Use

Just talk. The right skill picks itself up. You can also call one directly with `/name`.

**Code**

| You say | What runs |
|---|---|
| "let's build team invites" | `dev-flow` → plan: risk review, "what if the server dies / scales" check, a plan file for approval |
| "feature's done, what's next?" | `dev-flow` → review: inefficiency review, `/review`, `/simplify` |
| "does it really work?" / `/verify` | `verify`: starts the app, uses what changed, tries to break it, and saves how it did that for the next run |
| "ready to commit" / `/commit-gate` | `/perf` → `/optimize` → `/security-audit` on the diff, one go/no-go report. Never commits |
| "open a PR" / `/cpr` | `clean` → `pr-update`, ends with the PR link |
| "merge to master" | `dev-flow` → merge: `/cpr`, then waits for green checks, merges and pulls |
| "fix CI", "address the reviews" | `pr-ready` |
| "is it production ready?" | `dev-flow` → end: production audit with a scorecard and the "server dies / scale" answers |
| "dockerize this" / "the image is huge" / `/docker-tune` | `docker-tune`: fits the Dockerfile and Compose files to the project, protects volumes and secrets, and reports before and after numbers |
| "it's live, but we never looked at performance or security" / `/live-app-audit` | `live-app-audit`: identifies the stack, platforms and services, runs the audits above read-only, stops at a plan, then fixes one task at a time |
| "audit and optimize the entire codebase" / `/ultimate-audit` | `ultimate-audit`: loads `live-app-audit`, `optimize` and `docker-tune`, reads the whole codebase and its libraries' docs, then implements the improvements with before and after numbers and exact parity |

**Design** (Emil Kowalski's skills, flows from [aiforui.dev](https://aiforui.dev/skills))

| You say | What runs |
|---|---|
| "build a share menu, not sure how it should look" | `ui-flow` → build something new: `/prototype` (stops for your pick) → `/emil-design-eng` → `/break-ui` → `/improve-animations review` → `/learn-taste` |
| "the app works but the motion feels off" | `ui-flow` → fix an existing app: `/improve-animations remove` → `audit` → `find` → `/emil-design-eng` → `/improve-animations performance` |
| "build a filters drawer for mobile" | `ui-flow` → build for mobile: `/pick-ui-library` → `/gestures` → `/mobile-native` → `/improve-animations performance` |
| "polish the app" | `ui-flow` → polish: `/break-ui` → `/fix-layout-shift` → `/mobile-native` → `/improve-animations review` → `/emil-design-eng` |
| "animate this", "it stutters", "what's that called?" | the one matching skill, no flow (`/ask-emil` names it if unsure) |

**SEO**

| You say | What runs |
|---|---|
| "start SEO for mysite.com" | `seo-agency` → onboarding: asks the stage and your data sources, sets up `agency/` in your project |
| "what should we rank for?" | strategy: keyword patterns with buying intent, a read of page one |
| "write a page for <keyword>" | brief → write → fresh-context review → ship list |
| "weekly SEO pass" | Search Console quick wins, respects the 90-day wait, stops for your pick |
| "get us cited by ChatGPT/Claude" | AI visibility, with `/ai-seo` |
| "add structured data" | `schema` |

`seo-agency` keeps its state in your project's `agency/` folder, so the next session picks up where the last one stopped.

**Writing**

Two skills remove AI tells. Install both and pick per job, or keep the one you like.

| Skill | Use it for |
|---|---|
| `no-tropes` | a quick self-check on text the agent writes: PR bodies, commit messages, comments, docs |
| `humanizer` | rewriting existing text so it reads like its writer: 26 patterns, strongest first, voice matching |

**Growth**

| You say | What runs |
|---|---|
| "should I build this app or game?", "make my game shareable" | `app-idea-test`: tests the idea before any code, then designs a share moment that needs no reward |
| "why aren't users staying or paying?" | `product-growth-audit`: read-only audit of activation, retention and paid conversion, ends in a prioritized plan |
| "players quit my game on day one", "how should my game earn?" | `game-growth`: plans the core loop, first session, characters, reasons to return and revenue for a game idea or an existing game's code. Writes no game code |
| "make TikToks for my app", "which of my posts worked?" | `app-shorts`: slideshows and short videos from a format that already works, one sample first, then scheduling and a ranking by downloads |
| "who almost paid?", "win back abandoned checkouts" | `almost-paid`: segments, value, an offer per segment, never sends |
| "this landing page doesn't convert" | `cro` |

## Calling skills in each agent

The skills write `/name` for "the skill named `name`". Each agent calls it its own way:

| Agent | You call a skill | The model calls a skill |
|---|---|---|
| Claude Code | `/name` | the Skill tool |
| Cursor | `/name` | picks it from its description |
| OpenCode | `@name` | the `skill` tool |
| Codex | `$name` (or `/skills` to browse) | picks it from its description |

`/kickoff` adds a rule saying this to your working rules, so a model in OpenCode or Codex loads the skill instead of
typing `/name`. Skills that run other skills in order (`ui-flow`, for example) read their `SKILL.md` files directly,
which works in every agent.

## Copy by hand

```bash
git clone https://github.com/anilsoylu/famiglia-agent-skills.git
cp -R famiglia-agent-skills/skills/* ~/.claude/skills/                   # or your agent's skills folder
cp famiglia-agent-skills/skills/review/reviewer.md ~/.claude/agents/    # optional, Claude Code only
```

Installing replaces any skill you already have with the same name (for example a local `humanizer`).

## Updating

- Installed with `npx skills`: run `npx skills update` (`-g` for a global install). It tracks this repo, so you get a
  bundled skill's new version once famiglia picks it up. It only updates skills you already have: add `--discover` to
  install skills new in famiglia. `--prune` removes skills famiglia dropped, for project installs only; for a global
  install, remove them with `npx skills remove -g <name>`.
- Claude Code plugin: `/plugin marketplace update famiglia`. Codex: `codex plugin marketplace upgrade`.
