# famiglia

Agent skills that take a feature from plan to merged PR, design and animate its UI, run SEO for a site, and keep agent-written text from
reading as AI. For Claude Code, Codex, Cursor, OpenCode and any agent that supports the
[Agent Skills spec](https://agentskills.io).

- `dev-flow`: takes a feature from plan and risk review to a merged PR, then runs a production-readiness audit.
- `kickoff`: one command per project sets your working rules and subagents, plus Claude Code hooks that block commits
  to the default branch.
- `ui-flow`: runs Emil Kowalski's design flows (build something new, fix an existing app, build for mobile, polish)
  with his skills, which ship bundled.
- `seo-agency`: runs a site's SEO in stages, with a weekly Search Console loop and state kept in `agency/`.
- `bold-store-screenshots`: designs and renders an original App Store screenshot set and header art from an app's
  raw captures, then localizes it.
- `no-tropes` and `humanizer`: strip AI tells from PR bodies, commit messages and docs the agent writes.

## Install

```bash
npx skills add anilsoylu/famiglia-agent-skills                          # pick skills and agents interactively
npx skills add anilsoylu/famiglia-agent-skills --skill dev-flow review   # only some skills
npx skills add anilsoylu/famiglia-agent-skills --list                    # see what's in here
```

Add `-g` to install for your user instead of the current project. If you run the command from inside an agent
session, name the agent (`-a claude-code`, `-a codex`, `-a cursor`), or the CLI may install only to `.agents/skills/`.

### Claude Code plugin

```text
/plugin marketplace add anilsoylu/famiglia-agent-skills
/plugin install famiglia@famiglia
```

Outside an interactive session: `claude plugin marketplace add anilsoylu/famiglia-agent-skills`, then
`claude plugin install famiglia@famiglia`.

### Codex plugin

```bash
codex plugin marketplace add anilsoylu/famiglia-agent-skills
```

Then run `/plugins` inside Codex and pick **famiglia**.

Copy by hand and updating: [docs/guide.md](docs/guide.md#copy-by-hand).

## Try it

Just talk. The right skill picks itself up. You can also call one directly with `/name`.

| You say | What runs |
|---|---|
| "let's build team invites" | `dev-flow` → plan: risk review, "what if the server dies / scales" check, a plan file for approval |
| "does it really work?" / `/verify` | `verify`: starts the app, uses what changed, tries to break it, and saves how it did that for the next run |
| "ready to commit" / `/commit-gate` | `/perf` → `/optimize` → `/security-audit` on the diff, one go/no-go report. Never commits |
| "open a PR" / `/cpr` | `clean` → `pr-update`, ends with the PR link |
| "merge to master" | `dev-flow` → merge: `/cpr`, then waits for green checks, merges and pulls |
| "dockerize this" / "the image is huge" / `/docker-tune` | `docker-tune`: fits the Dockerfile and Compose files to the project, protects volumes and secrets, and reports before and after numbers |
| "it's live, but we never looked at performance or security" / `/live-app-audit` | `live-app-audit`: finds out what the project is built with, audits speed, stability, security, scale and services such as RevenueCat or Sentry, then stops at a plan for approval |
| "audit and optimize the entire codebase" / `/ultimate-audit` | `ultimate-audit`: loads `live-app-audit`, `optimize` and `docker-tune`, reads the whole codebase and its libraries' docs, then implements the improvements with before and after numbers and exact parity |
| "build a share menu" / "the app feels off" / "polish the app" | `ui-flow` → picks one of the four aiforui.dev flows and runs its Emil Kowalski skills in order |
| "start SEO for mysite.com" | `seo-agency` → onboarding: asks the stage and your data sources, sets up `agency/` in your project |
| "write a page for <keyword>" | brief → write → fresh-context review → ship list |
| "fix this text, it reads like AI" | `no-tropes` or `humanizer` |
| "should I build this app or game?", "make my game shareable" | `app-idea-test`: tests the idea before any code, then designs a share moment that needs no reward |
| "why aren't users staying or paying?" | `product-growth-audit`: read-only audit of activation, retention and paid conversion, ends in a prioritized plan |
| "players quit my game on day one", "how should my game earn?" | `game-growth`: plans the core loop, first session, characters, reasons to return and revenue for a game idea or an existing game's code. Writes no game code |
| "make TikToks for my app" | `app-shorts`: picks a format that already works, makes one sample for your approval, then the batch, and ranks posts by downloads |

All the tables (code, design, SEO, writing, growth): [docs/guide.md](docs/guide.md#use).

## What's inside

famiglia is twenty skills of its own (`dev-flow`, `review`, `verify`, `commit-gate`, `optimize`, `ci-speed`, `docker-tune`, `suck-codebase`,
`find-state-machines`, `live-app-audit`, `ultimate-audit`, `papercut`, `ui-flow`, `seo-agency`, `product-growth-audit`, `game-growth`, `app-idea-test`, `app-shorts`, `bold-store-screenshots`, `kickoff`) plus the best
skills they hand work to, bundled unchanged from their authors. `kickoff` can also install subagents (Claude Code, Codex,
OpenCode) and three hooks (Claude Code only). The full list is in [docs/skills.md](docs/skills.md); how it all fits together is in
[docs/guide.md](docs/guide.md).

## Contributing

Issues and PRs are welcome. [AGENTS.md](AGENTS.md) explains the layout, the scripts and the evals. In short: edit our
eighteen skills directly; never edit a bundled one, bump its pin in `vendor.json` instead. `scripts/check-refs.py` lints
our own skills: numbered steps, an `## If something fails` table, a description of at most 60 words, and a SKILL.md
under 500 lines.

## Credits

The bundled skills are byte-for-byte copies from their authors, pinned in `vendor.json`. The full list and licenses
are in [docs/skills.md](docs/skills.md#credits).

## License

famiglia's own code and skills are [Apache-2.0](LICENSE). Bundled skills keep their own licenses.
