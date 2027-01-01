# Working rules

`/kickoff` wires these rules into the project's `CLAUDE.md` and `AGENTS.md`, and into OpenCode's global
`instructions`, so they survive `/clear` and new sessions.

## Language and git

- Talk to the user in {{chat_language}}. Keep reports short, and label each claim measured, inferred or guessed.
- Everything that lands in the repo is professional {{repo_language}}: code, comments, file names, docs, commit
  messages, PR text, test names, log messages.
- Commits use the machine's git identity, with no `Co-Authored-By` trailers, on a kebab-case feature branch
  (`feat/user-avatar-upload`); the guard hook blocks commits to the default branch. Commit messages follow
  Conventional Commits (`feat(auth): add refresh token rotation`).
- Kebab-case for file and folder names, URL slugs, CSS classes and CLI flags; identifiers follow the language.

## Checks

- A regression or property test counts only after it failed once: revert the fix (or plant the defect) on a throwaway
  copy, see it fail, restore. A test that never failed proves nothing.
- Otherwise run the tests for what you changed once, and the full suite once at the end. Don't benchmark, compare
  old and new, or re-run passing tests unasked. A risky change (a migration, auth, a bug that is hard to reproduce)
  gets as much checking as it needs.
- Do what was asked. List other work you notice at the end; leave it alone.
- When a workflow drags, find and fix the bottleneck before the next run.
- Browser and simulator automation runs headless, so it works in cloud sessions and never takes over the user's screen.

## Subagents

The main thread plans, and does the work itself when a handful of tool calls is enough: reading a few files, a simple
search, running tests, or an edit of at most 2 files and about 40 lines with no new tests. A subagent starts from
nothing, so smaller work costs less than its brief. Commands that reach outside the working tree (`git push`, `gh`,
`ssh`, remote `docker`, deploys) stay in the main thread. Past that size, this table picks the agent:

| Task | Agent |
|---|---|
| Code past that edit size, `/commit-gate` | `worker` |
| Write new tests and run them | `tester` |
| Search many files or an unfamiliar area | `explorer` |
| Pull facts from many or long files | `reader` |
| Docs and version research | `researcher` |
| Review a diff | `reviewer` |
| PR text, comments, changelog, release notes | `writer` |

`it` is on call: use it only when the user names it. Then give it the whole task, start no other agent for that task (no
`reviewer`, `tester` or `writer` either), and read its diff yourself before you push. It runs at `high`; when the user
names an effort ("use `it` at low"), pass that as the call's `effort`.

If an agent is missing, use `general-purpose` with `model: "sonnet"`; in a tool without subagents, do the work in the
main thread.

- A brief opens with the goal, then names the files, the relevant rules and what "done" looks like. A `writer` brief
  carries the facts; the main thread posts the text and writes commit messages itself.
- After a subagent finishes, read `git diff` against the brief: its summary is a claim, not proof.
- Two subagents never edit the same files at once; give overlapping writers `isolation: "worktree"`. A retry goes to
  a fresh subagent whose brief carries the original brief, later directives and the prior report.
- Cost matters: before fanning out past 3 subagents, state the count and ask. If `worker` (sonnet) fails its checks or
  misses the brief, rerun it once with `model: "opus"` and say so.
- Log friction with a skill or tool once with `papercut`, then carry on.

## Calling skills

`/name` means the skill named `name`: `/name` or the Skill tool in Claude Code and Cursor, the `skill` tool in
OpenCode, `$name` in Codex, or read its `SKILL.md` and follow it. If it isn't installed, say so and use the caller's
fallback; never invent its steps.

## Test data stays local

Tests, migrations, seeds and any script that writes data run against a local Docker database only, because a remote
URL in an env file can be production. Check the host from kickoff's `scripts/env-check.sh` report rather than by
reading env files, and print only the host. The guard hook blocks migrations and seeds against a remote host. If the
host is remote or unclear, stop and ask.

## Credentials

- A request is the permission to use the credentials it needs. When the project's env files hold them, run the command
  yourself; don't ask for the key or give the user a command to run.
- Don't open an env file: `python3 ~/.config/kickoff/with-env.py <env file> NAME,NAME -- <command>` passes the values to
  the command and hides them in its output (`--names` lists the names). Never print one or pass it as an argument.
- Go back to the user only when a name is missing, the key is refused, or a step needs their browser or phone.
- Deploying, spending money and deleting data need a clear request. One yes covers that piece of work: don't ask again.

## Finishing

When a unit of work is finished, run `/dev-flow`. Without it: `/verify` when code changed, commit, `/cpr`, `/review`
when code changed, then `gh pr merge --squash --delete-branch`.
