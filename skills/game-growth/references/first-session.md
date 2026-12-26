# First session

What the player meets between tapping the icon and closing the game for the first time. In the median mobile game, about
78 of 100 new players don't open it on the next day (D1 about 22%, 16,262 games,
[GameAnalytics, 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-27-2026-mobile-pc-benchmarks_compressed.pdf),
measured), so this is usually where the work pays off first (`inferred`).

## Write the timeline

One row per thing the player sees or does. For an existing game, add `file:line`.

| Time or tap | The player sees | The player does | Why it is here |
|---|---|---|---|
| 0 | Loading | Waits | Needed; shorten it |
| … | … | … | … |

Then mark four moments:

1. **First real choice**: something with two sensible answers. Tapping the glowing button isn't a choice.
2. **First win**: the player did it, and the game showed it.
3. **First open goal**: something started and not finished, visible when the player stops.
4. **Last screen**: what the player sees before leaving. It should show what comes next.

Everything before the first win is a cost. For each item ask: can it go, wait or happen while the player plays? Usual
suspects are an account form, permission dialogs, a story introduction that can't be skipped, a settings choice the
player can't judge yet, an ad, and an offer.

## Teaching the game

The strongest evidence is a test with more than 45,000 players of three free web games
([Andersen et al., 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf), measured):

- In the complex, unfamiliar game, tutorials raised play time by 29% and levels completed by 75%. In the two games with
  familiar rules they showed no gain. (Andersen, 2012)
- Teaching at the moment of need beat a manual at the start: 16% more time and 40% more levels. (Andersen, 2012)
- Forcing the player to tap the right thing gave no meaningful gain over letting them play. (Andersen, 2012)
- A help button on demand did harm in one game: 12% fewer levels and 15% less play time. (Andersen, 2012)
- Limits: free web puzzle and research games, not paid or mobile ones, and tutorials didn't raise the return rate.

So:

| If | Then |
|---|---|
| The rules are familiar from the genre | Teach through easy first levels that can't be misread. Skip the tutorial. |
| One mechanic is new | Teach that one, when it is first needed, in the level itself. |
| The game is complex | Invest in teaching, and spread it over the first sessions. |
| You want to block the screen and force taps | Don't, unless playtests show people get stuck without it. |
| You add help, hints or a tutorial | Compare it with a version without it when there are enough players. |

## What to look for in the code

- Everything that runs before the first input: loading, sign-in, consent, remote configuration, a download.
- Whether a player who quits in the middle of the tutorial comes back to the same place or starts again.
- Whether progress is saved before the first exit.
- Difficulty of the first levels: the constants, and what happens after the first loss.
- When the first ad, offer, rating request and notification request can appear.
- Which steps send an analytics event. Loading needs one too: one vendor reports that a customer's biggest loss was
  during loading ([devtodev, 2017](https://gamedeveloper.com/business/how-to-optimize-the-tutorial-for-your-game), weak:
  no sample given).

## Permissions, accounts, ads and offers

We found no measured source on the best time for any of these. Our default is to hold all four back until after the first
win, and to test that when there are enough players (`inferred`). Explain in the game why a notification would help the
player before the system dialog appears, because the system usually asks only once.

Store rules still apply. Google Play bans unexpected full-screen ads at the start of a level
([Play ads policy, checked 2026-12](https://support.google.com/googleplay/android-developer/answer/9857753), official).

## A demo or a paid game

There is no "next day" goal here. Ask how soon the player reaches the part the store page promises. In one survey of 130
Steam demos, the median play time rose with the revenue group of the game: 7, 18, 38 and 65 minutes
([How To Market A Game, 2022](https://howtomarketagame.com/2022/10/26/what-is-a-good-median-play-time-for-a-demo-benchmark/),
weak: reported by developers, and a longer demo may be a sign of a good game, not the cause).

## What we don't know

There is no good evidence for a fixed "time to first fun", a target tutorial completion rate, or the right moment for an
account, ad or paywall. Say so when the owner asks for a number.
