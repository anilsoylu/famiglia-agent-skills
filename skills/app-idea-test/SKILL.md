---
name: app-idea-test
description: >-
  Test a mobile app or game idea before any code, or find the moment in an existing one that people share without a
  reward: verdict, sharper versions, share card, events. Use for "should I build this app", "is this game idea good",
  "make my game shareable". Paid invites go to a referral skill; weak retention or sales to /product-growth-audit.
---

# App idea test

Answer two questions before the owner spends weeks on code: is this worth building, and will the people who use it
show it to someone? The deliverable is a short report. Don't write app code in this skill.

Be willing to say no. An owner who asks "is this good?" is already attached to the idea, so praise costs them months and
a clear "don't build this version" saves them.

## 1. Learn what exists

- **New idea.** You need the idea in one line, who it is for, and how it makes money. Ask for what is missing in one
  message. If the owner can't answer or isn't there, pick the likeliest answer and mark it `assumed`.
- **Existing app.** Read the code before you ask anything: the core loop, the screen that shows a result or milestone,
  any share code, the analytics events and the links the app can open. Cite `file:line`. Ask for the finish rate if
  analytics exists but you can't read it.

Decide whether it is a **game** or an **app**, because step 2 differs. Something in between (a quiz, a streak app) gets
the test for the reason people open it: fun or a problem.

## 2. Test the idea

Mark each test `pass`, `weak` or `fail`, with one reason that quotes the owner's words or the code. Don't give scores
out of 10: a number made from one sentence looks measured and isn't.

**App: is there a problem that keeps coming back?**

| Test | Pass looks like |
|---|---|
| Strength | People already pay, or put up with an ugly workaround, to deal with it |
| Frequency | It returns daily or weekly without a notification |
| Money | The price fits how often it is used; a subscription needs a problem that recurs |

**Game: is there a round worth telling someone about?**

| Test | Pass looks like |
|---|---|
| Round | It ends, and a new player reaches the end in the first session |
| Replay | The next round differs, and the player knows what they would do better |
| Result | One line describes the outcome, and a friend would react to it |

Don't ask what problem a game solves; that question rejects good games. The common fault is an endless mode: with no
ending there is no result, so nothing to share. Give it an ending (a daily puzzle, a run, a season).

If web search is available, look for the two or three closest products and what their reviews complain about. That is
evidence for or against the idea; your own opinion is not. Without search, mark the market part `not checked`.

## 3. Give the verdict

Choose one and put it on the first line of the report:

- **Build**: every test passes, or one is weak and the fix is small.
- **Change**: a test fails and a different version fixes it. Give three sharper versions. Each changes one thing (the
  user, the moment of use, the round, the format) and says which test it fixes. Recommend one.
- **Don't build**: the main test fails and no version you can think of fixes it. Say why in two sentences.

For an existing app the question is whether to add sharing now: **Add**, **Change first** or **Not now**. When most
people don't reach the end, fix that first, because only people who finish have something to share.

## 4. Design the share moment

Design one moment, in this order:

1. **Trigger.** What did the person just do, and on which screen? Right after a result, record or milestone works best,
   while they still feel it. A share button on a home or settings screen has no moment behind it.
2. **Reason.** What does sharing say about the sender: skill, taste, luck, progress, a joke? If you can't finish the
   sentence "they send this because…", find another moment.
3. **Card.** List exactly what is on it: the result in large type, one detail that differs per person, the app name, and
   a challenge or question that a friend can answer. It must make sense to someone who never saw the app, at chat
   thumbnail size. Add a text version for chats.
4. **Destination.** Name the likely place (a group chat, Instagram Stories, X) and use its shape: text plus a link for
   chats, 9:16 for Stories.
5. **Landing.** What does the friend see after the tap? Best is the same puzzle or the sender's score to beat, playable
   on the web before installing. A bare store page loses the reason they tapped.

**No reward in the first version.** Coins for sharing bring shares from people who want coins, so you can't tell whether
the moment works. Never lock a feature behind a share either; stores can reject that. If unrewarded sharing works and
the owner wants to scale it, that is a referral program, and a different skill.

**Protect the sender.** On health, money, addiction, dating or location apps, the card leaves out the sensitive detail by
default, shows a preview first, and lets the person choose what appears. The app's own name or logo can give it away too,
so check those as well.

## 5. Decide what to measure

List the events with their properties, reusing names the app already has:

`round_started` → `round_finished` → `share_tapped` → `share_completed` → `share_link_opened` → `install_from_share`

(For an app, replace the round events with the start and end of its core action.)

Two of these are less reliable than they look, so say so in the report:

- `share_completed`: iOS reports whether the share sheet finished. Android doesn't reliably tell you, so compare
  platforms on `share_tapped`.
- `install_from_share`: a store visit drops the link's data. Android can pass it through the Play Install Referrer. iOS
  needs a campaign link (totals only) or an attribution service.

Don't predict downloads, share rates or revenue, even when asked. Give the formula and say which event fills each part:
`installs from sharing = finishers × share rate × link opens per share × installs per open`. Another app's published
rates are not a target.

## 6. Name the cheapest test

Pick one test that could prove the verdict wrong within days and before the full build: a paper or single-page web
version of one round, the share card sent to ten people who would be users, or a landing page with a price. State the
result that means go and the result that means stop **before** it runs, so the owner can't reinterpret it later.

## 7. Report and stop

Write in the owner's language, about one page, in this order:

```markdown
# <idea>: <verdict>
<Two sentences: why, and what to do next.>
## Tests            (test, result, reason)
## Sharper versions (only for Change; recommended one first)
## Share moment     (trigger, reason, card, destination, landing)
## Events           (name, when it fires, properties)
## Cheapest test    (what, go if, stop if)
## Assumed or not checked
```

Then stop and let the owner decide. If they go ahead, hand over to the skill for the next step if it is installed:
`/grilling` to stress-test the plan, `/dev-flow` to build, `/ui-flow` to design the card screen.

## If something fails

| Failure | Fix |
|---|---|
| The idea is too vague to test | Ask for one user, one moment of use and what they do today. Still vague: test your likeliest reading and mark it `assumed`. |
| The owner wants a download or revenue number | Give the formula from step 5 and the cheapest test that would fill it in. |
| No share moment passes the "they send this because…" check | Say so. Recommend growth that doesn't need sharing (store search, content) instead of forcing a button in. |
| The app has no analytics | List the events as the first change to ship, before the share card. |
| The owner insists on a reward | Ship without it first, then compare against a rewarded version with a referral skill. |
