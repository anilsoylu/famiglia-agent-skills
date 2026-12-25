# Deep checks

Four questions a checklist doesn't ask. Aim high in all four and be strict about proof: the target may sound
unreasonable, but nothing counts without evidence, and nothing ships that breaks the limits in the skill.

## 1. Which bug will come back?

Turn every bug this project has fixed into a search and a test.

1. Collect past bugs: `git log` for fix, revert and hotfix commits, closed issues, the changelog, crash reports and
   store reviews when you have them. In a long history, take the last year plus everything on money, progress, login and
   crashes.
2. Group them by root cause, not by screen: "a repeated request counts twice", "state used after the screen closed".
3. For each cause, search the whole project for the same pattern in places that were never fixed.
4. Plan one test per cause that states the rule for every input, as a property test where the stack has a library for
   it: "for any order and number of repeats, a reward counts once". An example test for each old bug is the fallback.

A squashed or missing history gets one line in the report. Don't guess at past bugs.

## 2. What must always be true?

1. Write down the rules that the code relies on but never states. Look at money, rewards, progress, access, time and
   order: a balance is never below zero, one ad gives one reward, a paying user always has access, saved progress never
   goes back, a finished match never reopens.
2. For each, find what enforces it: a database constraint, a type, one function that every path goes through, or nothing.
3. Try to break each rule on paper, then in a test: two taps, a retry after a timeout, two devices, an old app version,
   the app killed halfway, a wrong device clock, events out of order.
4. Give each rule one result:

   | Result | Means |
   |---|---|
   | Broken | a counterexample that was replayed against the real code |
   | Holds | every case was checked, or the database or type system makes a break impossible |
   | Holds within limits | tested up to a stated size, for example 3 requests in any order |
   | Unknown | say what would settle it |

   Passing tests alone never earn "Holds".

## 3. How fast could it be?

For each slow path that `/perf` measured, write the floor first: the data it must touch and the round trips that it
can't avoid. The target is the floor, not "10% better". A path at 100 times its floor needs another design, such as one
query instead of a hundred, and small tuning there wastes a release. A path near its floor is done, so leave it alone.

No measurement, no floor: put the path in the "Suspected" list.

## 4. What could be gone?

The safest fix is often less work: code, assets, libraries, requests and events that nobody needs.

- List dead code, unused assets and libraries, duplicate libraries, and requests or events that nothing reads, with the
  size or time each one costs.
- Before calling something unused, check dynamic access: names built at runtime, scene and resource files, native code,
  remote config, feature flags, deep links, scheduled jobs.
- An endpoint, field or table that the current client doesn't use may still serve an old version. Check the traffic, or
  keep it.
- Only plan a removal that the user of the app will feel (size, startup, memory) or that makes another fix safer.
