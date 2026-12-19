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
- Slowness is a bug: when a workflow drags, find the bottleneck and fix it before running it again.
- Browser and simulator automation runs headless, so it works in cloud sessions and never takes over the user's screen.

## Subagents

The main thread plans and makes small edits itself: at most 2 files and about 40 changed lines, with no new tests. A
subagent starts from nothing, so for a smaller change the brief costs more than the change. Commands that reach
outside the working tree (`git push`, `gh`, `ssh`, remote `docker`, deploys) stay in the main thread.

| Task | Agent |
|---|---|
| Code past the small-edit rule, `/commit-gate` | `worker` |
| Write and run tests | `tester` |
| Search the codebase | `explorer` |
| Read known files | `reader` |
| Docs and version research | `researcher` |
| Review a diff | `reviewer` |
| PR text, comments, changelog, release notes | `writer` |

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

## Finishing

When a unit of work is finished, run `/dev-flow`. Without it: commit, `/cpr`, `/review` when code changed, then
`gh pr merge --squash --delete-branch`.
