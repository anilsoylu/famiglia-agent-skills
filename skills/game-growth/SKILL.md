---
name: game-growth
description: >-
  Plan why players get attached to a game, come back and pay, for a new idea or an existing game's code: core loop,
  first session, characters and legacy, retention, revenue model. Ends in a prioritized design plan, no game code. For "players quit on day one", "make my characters matter", "how should my game earn". Non-games go to
  /product-growth-audit.
argument-hint: "[game idea, or the part of an existing game to start with]"
---

# Game growth

Answer one question for someone who may be new to making games: why would players care about this game, come back to it
and pay for it? The deliverable is a design plan. Don't write game code in this skill.

Generic advice is the main risk. "Add daily rewards, a guild and a battle pass" fits no game in particular, and it costs
a small team months. Every recommendation must name something in *this* game and say why it fits the genre, the platform
and the number of players.

## Limits

- **No gambling-like mechanics, fake urgency or pressure on children.** That means no paid random rewards as a growth
  idea, no countdown that isn't true, no guilt messages ("your hero is crying"), no sales aimed at children. If the game
  already has one, report it as a problem and offer an honest replacement. The reasons are in `references/monetization.md`.
- **Store rules and law change.** Open the store's own page on the day you give advice about it, and say that legal
  points are not legal advice.
- **Read-only.** In an existing game, change no code, no live settings and no analytics or store configuration. Read
  credentials without printing them, and put no player's name, email or ID in the report.
- **Say where a claim comes from.** Use the labels below, and never fill a gap with a number you remember. That includes
  store fees, account prices and tax rates: open the page today, or write "look this up" with no number. "From memory"
  is not a label.

| Label | Use it for |
|---|---|
| `measured` | A number from this game's data or from a study with a method. Give the source, the year and the sample size. |
| `code` | Something you read in this game. Give `file:line`. |
| `expert` | A developer's or regulator's statement. Give the name and year. |
| `inferred` | Your own conclusion from the points above. |
| `assumed` | A fact about the game that the owner has not confirmed. |

## Plain words

Explain each expert term the first time it appears in the report, in half a sentence. Use these meanings:

- **Core loop**: the action the player repeats, the result, and the reason to do it again.
- **Meta**: everything around the loop that lasts between sessions, such as levels, collections and upgrades.
- **D1, D7, D30**: the share of new players who open the game again 1, 7 or 30 days after the first day.
- **Funnel**: the steps from first launch to a goal, with how many players are left at each step.
- **Source and sink**: a source gives the player currency, a sink takes it away.
- **Live ops**: events, seasons and offers that someone has to keep producing after release.

## 1. Identify the game

Decide the mode first:

- **New game**: there is an idea and no playable build. Ask for what is missing in one message. If the owner can't
  answer or isn't there, pick the likeliest answer and mark it `assumed`.
- **Existing game**: read the code before you ask anything, because it answers most of the list below. Look for the
  first scene or screen, the tutorial, save and load, reward and price constants, death or reset, shop, ads,
  notifications and analytics events. Then ask only what the code can't tell you.

Fill in this card and show it to the owner before the analysis, so a wrong assumption is caught early:

| Field | Why it matters |
|---|---|
| Genre and one-line pitch | Decides which reasons to return make sense |
| Platform | Decides ads, prices, session length and benchmarks |
| Players: solo, co-op, competitive; online or offline | Decides whether anything social is possible |
| Lasting character, team or world: yes or no | Decides whether step 4 applies |
| Has an end, or is meant to be played for months | Decides whether daily return is a goal at all |
| Audience, and whether children are likely players | Decides what may be sold and shown |
| Team size and hours per week | Decides whether live ops is possible |
| Current or planned way to earn | Input for step 6 |
| Data: analytics, store reports, reviews, playtests | Decides what can be measured |

Then cross out what does not fit. Write the crossed-out items into the report with the reason, because "we should add a
guild" will come back later.

| If the game is | Leave out |
|---|---|
| Offline or single-player | Guilds, chat, live leaderboards, cosmetics that only other players would see |
| Finite (story, premium, has an ending) | Streaks, daily rewards, energy, reminders to return. Aim for finishing and word of mouth. |
| On Steam | Every kind of ad, rewarded ones included ([Steamworks, checked 2026-12](https://partner.steamgames.com/doc/marketing/advertising)) |
| Without a lasting character (puzzle, arcade) | Bloodlines and bonding. Use mastery, collections or a daily puzzle. |
| Made by one or two people | Battle pass, seasons, subscription, weekly events |
| Likely to be played by children | Paid random items, behaviour-based ads, countdown offers, harsh permanent loss |
| Competitive with a shared world | Selling power, private easier modes |

## 2. Core loop

Write the loop as one sentence: *the player does X, the game answers with Y, so now the player wants Z*. Then write it
at three lengths: seconds (the action and its feedback), minutes (a goal and its reward), days (what grows).

- **Existing game**: trace each part to `file:line`. A part you can't find in the code is a finding.
- **Test on paper**: take away rewards, menus and story. Is the action still worth repeating? Daniel Cook separates
  loops, which players repeat, from arcs, which are used up once and need new content each time
  ([Cook, 2012](https://lostgarden.com/2012/04/30/loops-and-arcs/), expert).
- **Test with people**: give a rough build to about five strangers, explain nothing, and see whether they restart
  without being asked and can say what they were trying to do (`inferred`, our starting point; no study found).

If the loop fails, say so and put it first in the plan. Characters, streaks and shops built on a weak loop only delay
the answer.

## 3. First session

Read `references/first-session.md`. Write the first session as a timeline, from tapping the icon to the first moment the
player feels clever, powerful or curious. For an existing game, take it from the code: every loading screen, dialog,
permission, forced tap, ad and offer, each with `file:line`.

Mark on the timeline: the first real choice, the first win, the first open goal, and what the player sees when they
stop. Anything that stands before the first win needs a reason to be there.

## 4. Characters, growth and legacy

Skip this step if the card says there is no lasting character, team or world, and say in one line that you did.

Read `references/characters-and-legacy.md`. Answer in order:

1. What decision does the player make that changes this character?
2. What does the character show in return: a look, a line, a number, a habit?
3. What does it become over time, and what does each step of growth cost or give up?
4. When it dies, retires or is replaced, what stays: an object, a trait, knowledge, a place, a story?

## 5. Reasons to come back

Read `references/retention.md`. Pick **one** main reason that fits the genre and at most one supporting reason. Describe
the smallest version that one person can build, and what happens to a player who was away for two weeks.

For a finite game, answer a different question: what makes the player finish it and tell a friend?

## 6. What players pay for

Read `references/monetization.md`. First name what players love in this game, then choose something to sell that doesn't
let them skip it or spoil it. Recommend one revenue model, give the reason it fits, and name the closest alternative and
why it lost. If the game has a currency, list every source and sink.

## 7. Measurement

Read `references/benchmarks.md`. List the few events that would prove or disprove the plan, and for each planned change
name one number, its value today (or "not measured") and the result that would make you undo the change.

- With data: give the sample size next to every rate, leave out the team's own devices, and check that an event didn't
  just start, stop or change its name before you call a drop real.
- Without data: say so. Don't guess today's D1. Making the first session measurable becomes one of the first tasks.
- Compare only with the same platform, year, percentile and day. Never state a target for the share of paying players or
  revenue per user: we found no source with a method.

## 8. Report

Write in the owner's language. Put the report where the owner keeps plans, or in the reply if there is no such place.
Lead with the answer: the one thing that matters most and why.

**New game** (a short game design document):

1. The game in one paragraph, and the card from step 1
2. Core loop at three lengths
3. First session, as a timeline
4. Characters, growth and legacy, or why there are none
5. The main reason to come back
6. Revenue model, and what will never be sold
7. What to build first: the smallest version that tests the loop, then the order of the rest
8. What was left out and why, open questions, what is `assumed`

**Existing game** (a prioritized list):

1. The main problem in two or three sentences, with its evidence
2. The card, and what could and couldn't be measured
3. The first session today, as the timeline table from step 3: one row per step, from opening the app to the first win,
   each with its own `file:line`
4. The list, in priority order
5. What not to do, and why
6. Open questions

Each item in the list has: the problem, the evidence with its label, the change in terms of this game, the effort (hours,
days or weeks for this team), the number that will show whether it worked, and the result that would make you undo it
("undo if ...").

Set the order by where players are lost first, because nobody who left on day one will see a legacy system or a shop:

| Priority | What belongs here |
|---|---|
| P0 | Bugs that lose progress or purchases, anything from the Limits section, a first session that can't be finished |
| P1 | A weak core loop, then the first session, then the missing events that hide the problem |
| P2 | Attachment, growth, and the main reason to come back |
| P3 | Revenue changes and experiments |

Move a revenue item up only when the data shows that players already stay. Keep the list short enough for the team to
finish; five good items beat twenty.

Then stop and ask for the decisions that belong to the owner: scope, money and the direction of the game.

## If something fails

| Failure | Fix |
|---|---|
| The idea is one vague line and the owner isn't there | Choose the likeliest card, mark every guess `assumed`, and list the two or three guesses that would change the plan. |
| The code is too large to read in full | Read the first launch, one full loop, save and load, and the shop. Say what you didn't read. |
| There is no analytics | Work from the code, reviews and a five-person playtest. Label findings `code` or `inferred`, and plan the events. |
| Fewer than about 100 new players in the data | Give counts, not only percentages, and call the result a direction, not proof. |
| The owner asks for a loot box, fake countdown or guilt message | Say no, give the reason from `references/monetization.md`, and offer an honest design for the same goal. |
| The owner wants a feature the card rules out | Explain what it would need (players online, weekly content) and what gives the same feeling without it. |
| A store page or law can't be opened | Leave the claim out and list it as something to check before release. |
| You want a number that isn't in the references | Look for a source with a method and a year. None found: write that there is no reliable number. |

## Related skills

- `/app-idea-test`: is this idea worth building at all, and will players share it.
- `/live-app-audit`: speed, crashes and security of a released game.
- `/product-growth-audit`: the same kind of question for an app that isn't a game.
