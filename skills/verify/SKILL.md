---
name: verify
description: >-
  Prove a code change works by running the app, using what changed and trying to break it. Run before committing a
  change to what the app does, not docs or tests alone. For "verify it", "does it really work", "try it first".
  Matching a screen to a design goes to /visual-verify; reading the diff for bugs goes to /review.
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify-scope.py), Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/verify-scope.py *)
metadata:
  version: 1.0.0
---

# Verify

Passing tests and a clean typecheck show that the code agrees with itself. This skill shows that the change works: start
the real app, do what a user would do with the changed part, then try to break it.

Only an observed result counts. Code you read, a test that passed or a build that finished is not one.

## 1. Check whether there is anything to verify

`scripts/verify-scope.py` compares the working tree with the default branch and with the last tree that passed. If a
`VERIFY-SCOPE` block appears below, use it. Otherwise run `python3 <this skill's folder>/scripts/verify-scope.py` from
the project directory and use its output.

!`python3 ${CLAUDE_SKILL_DIR}/scripts/verify-scope.py || true`

- `result: skip (...)`: write `verify: skipped, <reason>` and stop. Don't start the app.
- `result: run`: `changed:` lists the code to verify. After an earlier pass (`verified: older tree`), concentrate on what
  you edited since then.
- Keep the `fingerprint:` value for step 6.

Three cases where you decide, not the script:

- **More edits are coming.** A commit in the middle of a task waits: write `verify: later, <what is still open>`, and run
  this skill once on the finished work, before its last commit.
- **The app never loads the changed files**, such as prose the script couldn't classify: skip, and say why.
- **The user asked for it by name** and the script says skip: verify the latest change anyway, unless that same code
  already passed.

## 2. Say what should be true

From the user's request and the diff, write one to five statements someone could see to be true or false in the running
app: "deleting a note removes it from the list", not "the delete handler is correct". Include one existing behaviour next
to the change that must still work. A change with no visible effect (a refactor) gets statements about what must stay the
same.

## 3. Start the app

1. `recipe:` names a file: read it and follow it. In a project, that file is the authority on how to build, start and
   reach the app.
2. `recipe: none`: work it out from `CLAUDE.md`, `AGENTS.md`, the README, `package.json` scripts, the Makefile and
   compose files. Prefer the command the project's own developers use.
3. Before anything that writes data, check where it writes. The database, cache and storage must be local: `localhost`,
   `127.0.0.1`, `::1` or a compose service. A loopback port can still be a tunnel to production: check what listens on
   it (`lsof -nP -iTCP:<port> -sTCP:LISTEN`) and, when that is `ssh`, what the project's notes or `~/.ssh/config` say
   about the port. The `kickoff` skill's env-check script prints the hosts, if it is installed. Don't open env files that
   hold secrets. Remote or unclear: don't run that part, and say so in the report. The same goes for real payments,
   emails, push messages and paid APIs.
4. Start it in the background on a free port, and wait for a ready signal (a health route, a log line, an open port) with
   a time limit. Don't use a fixed sleep. Don't stop or restart a server the user already has running.

| Project | How to use it |
|---|---|
| Web app | A headless browser (the project's Playwright, or a temporary one outside the repo). Click and type; read the page, the console errors and the failed requests |
| API or worker | Real requests with `curl`, or a real job on the local queue. Check the status, the body and what was stored |
| CLI or script | Run the built command in a temporary folder. Check the output, the exit code and the files it wrote |
| Library | A short throwaway script that imports the built package the way a user would |
| Expo or iOS app | A headless simulator, following `ios-simulator-ops` if it is installed. Never open Simulator.app. Take a screenshot of each state you claim |

## 4. Use the change, then try to break it

Test what changed and the one behaviour next to it, never the whole app. Match the effort to the change:

| Change | Do |
|---|---|
| Small: one behaviour, a few lines | The normal case and the one attempt most likely to break it |
| Medium: a feature or an endpoint | The normal case and three to five attempts |
| Risky: auth, payments, a migration, data loss | Every attempt below that fits |

1. Do the normal case from start to finish, once per statement of step 2.
2. Pick the attempts from this list that fit, and run them. Skip the rest without listing them.
   - Empty, missing, huge or oddly formatted input: emoji, quotes, right-to-left text, a negative number, a wrong type.
   - The same action twice, quickly and later; back, refresh or cancel halfway.
   - A record that is gone, belongs to someone else, or was changed by another tab.
   - Permission denied, signed out, a setting or flag switched off.
   - The network or a dependency failing, then coming back.
   - State that survives: restart the app, switch the data under an open selection, cross midnight or a time zone.
   - Values at the edge: zero items, one item, exactly the limit, one over it.
3. After each attempt, check that the app is still up and the normal case still works. A crash that only shows on the next
   request is the kind of bug tests miss.

Stop at about three minutes for a small change and ten for any other, not counting the first build. Report what you saw
by then and put the rest under `not run`; go on only when the user says so.

## 5. Fix what broke

- A failure caused by this change: fix it, add a test that fails without the fix when the project has tests, then repeat
  the failed attempt and the normal case. Run step 1's script again, because the fingerprint changed.
- A failure that also happens without this change: report it under `also seen`, don't fix it.
- The right behaviour is unclear, or the fix goes beyond the change: report it and ask.

After two failed fixes of the same problem, stop and report `FAIL` with what you know.

## 6. Clean up and record

1. Stop every process, container and simulator you started, and only those. Delete temporary files and test records.
2. On `PASS`, run `python3 <this skill's folder>/scripts/verify-scope.py --mark <fingerprint>`, with the fingerprint of
   the code you tested. The next run then skips until code changes.
3. Save the recipe when the project had none and the app ran, also when step 1's script failed. Write
   `<project root>/.claude/skills/verify/SKILL.md`, or the same path in the package folder in a monorepo, under 40 lines.
   If that path holds this skill itself, use `verify-<project>` as the folder and the name:

   ```markdown
   ---
   name: verify
   description: Build, start and check <project> after a change to what it does. Not for docs or tests alone.
   ---

   1. Needs: <local services and how to start them, names of required env vars, never their values>
   2. Start: <command>, ready when <signal>, on <port>
   3. Reach it: <how to sign in locally, seed data, main routes or commands>
   4. Check: <the two or three flows that matter most in this project>
   5. Stop: <command>
   ```

   Write only commands you ran and saw work. The file goes into the same commit as the change. When an existing recipe
   sent you wrong, correct that line; otherwise leave it alone.

## 7. Report

End every run that got past step 1 with this block, in this order. Explain below it if needed.

```
verify: PASS | FAIL | NOT VERIFIED
ran:       <how the app was started>
saw:       <each statement → what you observed>
tried:     <each attempt to break it → result>
fixed:     <what broke and the fix, or none>
also seen: <problems that were there before, or none>
not run:   <what you couldn't check and why, or none>
```

- `PASS`: every statement was observed and no attempt broke the change. Attempts you ran out of time for are listed under
  `not run`; a statement you didn't get to makes it `NOT VERIFIED`.
- `FAIL`: something the change should do doesn't work. Don't commit it.
- `NOT VERIFIED`: the app didn't start, or the changed part couldn't be reached. Give the command and its error. Never
  call this passed, and never swap in tests or reading the code instead. The user decides whether to commit.

This skill doesn't commit, push or deploy.

## If something fails

| Failure | Fix |
|---|---|
| No `VERIFY-SCOPE` block, or it shows the literal `!` line | Run `python3 <this skill's folder>/scripts/verify-scope.py` by hand from the project directory. |
| The script prints `error:` or there is no `python3` | Take the scope from `git diff` and `git status`, or from the user's words and the files when git doesn't run. Look for `<project root>/.claude/skills/verify/SKILL.md` yourself, skip the mark, and do every other step, the recipe and the report included. |
| `--mark` prints `not marked` | The code changed after your last check: run step 1 again and repeat the normal case on the new code. For uncommitted edits inside a submodule, go on without the mark. |
| The app doesn't build or start | If this change broke it, that is a `FAIL`: fix it. If it also fails without the change, report `NOT VERIFIED` with the error. |
| A required service is down (Docker, a tunnel, a simulator) | Start it if the project's rules say how. Otherwise ask the user, and report `NOT VERIFIED` until it is up. |
| The sandbox blocks opening ports | Run the app's real entry point in the closest way that works (requests fed in memory, a Unix socket). Say so under `not run`, with the command that checks it on a real port. |
| The port is taken | Use another free port. Never stop a process you didn't start. |
| Sign-in needs a real account or a one-time code | Use the project's test account or local bypass if it documents one. Otherwise check what works signed out and list the rest under `not run`. |
| No browser for a web app | Check the routes with `curl`, and list the clicks you couldn't do under `not run`. |
| The recipe can't be written (read-only folder, a deny rule) | Put the recipe in the report and go on. |
