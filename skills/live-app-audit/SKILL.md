---
name: live-app-audit
description: >-
  Whole-project engineering audit of an app or game that already has users: speed, stability, security, scale and
  its RevenueCat, PostHog, Sentry or AdMob setup, on any stack. Ends in a plan, then fixes with no new features.
  For "it's live but we never looked at performance or security". One slow screen goes to /perf, growth to
  /product-growth-audit.
argument-hint: "[optional area, platform or known complaint to start with]"
---

# Live app audit

Make a live app or game faster, smoother, more stable and safer, while it stays the same product to the people using
it. The run has two parts: a read-only audit that ends in a plan, and the fixes after the owner approves that plan.

If the user named an area, a platform or a complaint, start there, then cover the rest.

## Limits

These hold in both parts. When a fix can't be made inside them, stop and ask.

- **Same product.** No new features, redesigns, game balance, economy, price or rule changes. List such ideas at the end.
- **Old versions keep working.** Many users never update. API responses, data saved on the device (save files included)
  and migrations stay backward compatible.
- **User data, progress and purchases come first.** Every migration has a way back. Add an index to a large table
  without locking it.
- **Production is off limits for tests.** No load tests or security probes against live servers. Use a local or test
  environment.
- **Dashboards are read-only.** Don't change settings in RevenueCat, PostHog, Sentry, AdMob or a store console. Write
  the steps for the owner instead.
- **Only what exists.** Don't add, suggest or report as missing a platform or service the project doesn't use.
- **Secrets stay secret.** Report where a key is exposed, never its value.

## Part 1: audit and plan (no code changes)

1. **Identify the project.** Fill this table from the code, not from the README, and show it to the user:

   | Question | Examples |
   |---|---|
   | Stack and version | Expo, React Native, Swift, Kotlin, Flutter, Godot, Unity, web |
   | Platforms it is live on | iOS, Android, web, desktop |
   | Backend, database, hosting | what it is, or "none" |
   | Outside services | RevenueCat, PostHog, Sentry, AdMob, others |
   | Release paths | store release, OTA, web deploy, backend deploy |

   A platform folder or an export preset doesn't prove that platform is live. Ask when the repo can't settle it. The
   rest of the run covers only what is in this table.

2. **Name the complaint.** Skip this without one. "It lags" can be several different problems, so list the two or three
   it could be, each with its expert term and the sign that tells it apart: *frame drops* (stutters with no network
   too), *input latency* (smooth, but reacts late), *network latency* (only online, worse on a weak connection). Say
   which one the code points to and why, and let that choose what you measure first.

3. **Record the baseline.** Run the build and the tests and write down the result, including what already fails. Measure
   what you can: startup, frame time, memory, app or bundle size, request latency, query counts. Write "not measured"
   with the reason for the rest, and never give an estimate as a number. If you need a real device, dashboard access or
   production numbers, say exactly what the owner should send.

4. **Audit with the skills below.** Read each skill's `SKILL.md` and all of its reference files in full, when you
   reach that skill and not all at the start, so the context isn't full before the work begins.

   | Skill | Use it for | Limit in this part |
   |---|---|---|
   | `/dev-flow` | its "end" stage: production readiness, "if the server dies", "when it scales" | read-only |
   | `/perf` | find where the time goes by measuring | baseline and profile, no fixes |
   | `/find-state-machines` | invalid states the code can reach: game loop, matchmaking, connection, purchase, ads | find and document, no fixes |
   | `/security-audit` | the trust boundaries of this project | guidance mode; full mode only when the user asked for it by name or said yes to its cost |
   | `suck-codebase` | its way of listing problems (step 2) | read its `SKILL.md` as a file, because it can't be called; never run its refactor |

   Then go through `references/platforms.md` (client by stack, backend, scale, security) and `references/services.md`
   (outside services), only the sections that match the table. Add what matters for this project and isn't listed.
   Use other installed skills that fit the stack, for example `/write-swift`, `/vercel-react-best-practices`,
   `/animate-expo`, or a RevenueCat or Sentry skill. With no skill for the stack, as with Godot, use the official docs for
   the version the project runs.

5. **Go past the checklist** with `references/deep-checks.md`: past bugs that live on elsewhere, rules that must always
   hold and how to break them, how fast each slow path could be, and what could be removed.

6. **Write each finding with its proof:** its expert term with a plain explanation, `file:line`, the evidence,
   what the user of the app notices, the platforms it affects, and the size and risk of the fix. Put what you couldn't
   prove in a separate "Suspected" list. Report a code structure problem only when it causes one of these findings or
   makes its fix risky.

7. **Write the plan** to a new file in `plans/`, in the repo's naming style:
   - First: holes someone can exploit today, data loss and purchase errors. Then the rest, highest effect on users and
     lowest risk first.
   - One small, reversible change per task, each with a `Done when:` line that can be checked. A speed task's line has the
     number that keeps the change, written before anyone measures the result: "keep if startup drops by at least
     200 ms, else revert".
   - Each task names its guard: the test, lint rule, type, database constraint or CI limit (bundle size, queries per
     request) that fails if the problem returns. Write a rule into a docs file only when nothing can check it.
   - Group the tasks by release path. Aim for few deploys and store releases: join migrations, indexes and SDK updates
     that touch the same place. Fix queries and wasted work before suggesting more servers.
   - Put a server change that old versions need before the client release that depends on it.

8. **Stop.** Show the table, the most important findings, what you couldn't measure and the plan's full path. Add up to
   8 expert terms from the findings, the ones that change most what the user would ask for next: a plain sentence each,
   and where it shows up in this project. Wait for approval.

   In the same message, offer the full security audit as a separate yes or no. It starts several agents, and in a test
   a 7-file repo took about 20 minutes and 250,000 tokens, so a real project costs more.

## Part 2: fixes (after approval)

9. **Work through the plan one task at a time**, each through `/dev-flow`: build, review, commit, merge. The repo's own
   rules on merging and deploying win. Deploy or submit to a store only when the user asks.
   - No test covers the behavior you're about to touch: first write one that pins what it does now.
   - Speed work: `/optimize` on the exact spot that `/perf` found, never across the project. Take the same measurement
     before and after, and revert a change that misses the number in its `Done when:` line.
   - Add the task's guard and see it fail once on the old code. A guard that never failed proves nothing.
   - Purchases and ads: check them with the store sandbox and test ads.
   - Check every live platform on its own, and name the ones you couldn't check.
10. **Keep the plan current.** Mark each finished task and add a line on what the next one needs to know, so a new
    session can continue from the file alone.

## Final report

You're done when every task is finished or has a reason why not, the tests pass, and no known behavior change is left.
Report, in the user's language:

- before and after values, and the guard each fix left behind, with "not measured" where that is the truth
- pending deploy, store and dashboard steps, in order
- what you left out and why, and ideas that were out of scope
- the numbers to watch after release, and what would mean "roll back"

## If something fails

| Failure | Fix |
|---|---|
| The project doesn't build or its tests already fail | Record it in the baseline. If it blocks the audit, make it the first task in the plan. |
| No device, simulator or profiler for a platform | Audit that platform from code, mark its numbers "not measured" and give the owner steps to measure on a device. |
| No access to a dashboard (Sentry, PostHog, RevenueCat, AdMob) | Audit the code side, and ask for the export or screenshot that would settle the open questions. |
| One of the skills isn't installed | Say so, cover its area from `references/platforms.md` and note the gap in the report. |
| A fix would break an old app version | Keep the old path working next to the new one, and plan its removal for when that version is out of use. |
| A fix changes what users see or how the game plays | Stop and ask. Don't ship it as an optimization. |
| The audit doesn't fit in one session | Save the findings so far in the plan file with the areas still open, and continue from there. |
