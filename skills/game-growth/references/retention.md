# Reasons to come back

Pick one main reason that fits the genre, and at most one supporting reason. Each has a cost, and several of them hurt
the game when they don't fit.

## Before you add anything

- A reason to return can't replace a loop that is worth repeating. If step 2 of the skill failed, stop here.
- When you reward something players already enjoy, prefer feedback on skill and surprises over "do X to get Y". Across
  128 experiments, expected rewards lowered people's own interest in an activity, and praise raised it
  ([Deci, Koestner & Ryan, 1999](https://leeds-faculty.colorado.edu/dahe7472/deci%201999.pdf), measured; not about games,
  and disputed by earlier reviews).
- Players who felt free, capable and connected to others enjoyed games more and wanted to play again, but the effect on
  future play was modest ([Ryan, Rigby & Przybylski, 2006](https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf),
  measured, correlation). Use the three as questions: does the player choose, get better, belong?

## Choose by genre

The genre column is our judgement (`inferred`).

| Reason | Fits | Doesn't fit | Smallest version |
|---|---|---|---|
| **Open goal**: something started and nearly done | Almost every game with progress | One-sitting games | The last screen shows the next unlock and how far it is |
| **Daily puzzle**: one shared puzzle a day | Puzzle, word, short arcade | Long sessions, story, content that can't come from a shared seed | One date-based seed and a result to share without spoilers |
| **Offline progress**: the game worked while you were away | Idle, tycoon, farming | Skill games, story games | A summary of what happened and one decision to make |
| **Growing character or world** | RPG, management, life simulation | Arcade, abstract puzzle | See `references/characters-and-legacy.md` |
| **Mastery**: beat your own best | Arcade, roguelike, racing | Cosy and story games | A personal record and a replay with the same seed |
| **Streak**: days in a row | A real daily habit of a few minutes | Anything longer, finite games, children | One tiny action counts; a missed day can be repaired |
| **Other people** | Online games with enough players at the same time | Offline and single-player games, a new game with few players | Compare a result with one friend, without a live server |
| **Events and seasons** | Games with a team that can keep producing | One or two people | Replayable rules that change by date, not new content |

A single-player game that has an end needs none of these. Help the player reach the good part, finish, and tell someone.

## What the evidence says

**Daily puzzle.** Wordle had one puzzle a day that took minutes, a word everyone shared, and a result to share without
spoilers ([Wardle in Game Developer, 2022](https://www.gamedeveloper.com/marketing/josh-wardle-reflects-on-the-the-unconventional-road-to-wordle-s-success),
expert). One success isn't proof for the format.

**Streaks.** The numbers come from Duolingo, a learning app, so treat them as a hint for games.

- Counting a day after one lesson, apart from the daily goal, raised D14 retention by 3.3% in relative terms
  ([Duolingo, 2020](https://blog.duolingo.com/improving-the-streak), measured, the company's own test).
- Allowing two days of protection raised daily users by 0.38% in relative terms
  ([Duolingo, 2022](https://blog.duolingo.com/how-duolingo-streak-builds-habit), measured, no sample given).
- A broken streak discourages people. Offer a repair and don't put the break on show
  ([Silverman in UDaily, 2024](https://udel.edu/udaily/2024/march/power-of-streaks-motivation-jackie-silverman), expert).

**Offline progress.** A limit on what players earn while away pushes them to return, yet good games without a limit keep
players too. Rising costs slow things down more gently, and new mechanics at milestones keep it fresh
([Pecorella, 2016](https://www.slideshare.net/slideshow/idle-chatter-gdc-2016-59734260/59734260), expert, no figures).

**Limits on play.** Players of the World of Warcraft beta hated earning half the experience points when tired. Blizzard
kept the mechanic and showed it as a rest bonus: 200% going down to 100%, not 100% going down to 50%
([Pardo in Game Developer, 2010](https://www.gamedeveloper.com/game-platforms/gdc-blizzard-s-core-game-design-concepts),
expert). Reward the return; don't punish the play. We found no opened, measured source for energy systems, so don't
present one as proven.

**Other people.** Feeling connected to others predicted enjoyment and the wish to keep playing in a survey of 730 online
RPG players (Ryan et al., 2006, measured, linked above). That says nothing for an offline game.

**Notifications.** We couldn't open a measured source on how many to send. Send one only when something in the game is
ready and the player would want to know, and let them choose which kinds (`inferred`).

## The player who was away

Walk through the return after two weeks, in the code if there is some:

1. Does the game still know them, and does the save load after an update?
2. Do they see what they were doing and one easy next step?
3. Did they lose anything because they were away? If so, remove that.
4. Are they hit by a pile of pop-ups, offers and missed rewards?

We found only vendor claims about comeback gifts, with no measured effect. A short "where you were" screen is the
cheaper first try (`inferred`).

## When it backfires

- **A shortcut past the loop.** Diablo III's auction house was used regularly by over half the players, and its former
  director said that it hurt the game, because buying loot replaced hunting for it
  ([PC Gamer, 2013](https://pcgamer.com/diablo-3-auction-house-jay-wilson), expert).
- **Taking away something players earn from.** Clash Royale removed its season shop and was flooded with bad reviews,
  although Supercell says activity rose
  ([mobilegamer.biz, n.d., read 2026-12](https://mobilegamer.biz/how-did-we-misjudge-this-so-badly-what-supercell-learned-from-its-fierce-clash-royale-community/),
  expert). Announce a removal and replace the value.
- **Content nobody can keep producing.** A season is a promise. If one person makes the game, a missed season looks like
  a dead game (`inferred`).

## Reading a drop

GameAnalytics' own advice, without a method: a loss by D7 points to the core or to motivation, and a loss by D28 to the
pace of new content
([GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf),
weak). For a loss on day one, go to `references/first-session.md`.
