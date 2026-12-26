# Measurement and benchmarks

## What to log

Start with these. A small game rarely needs more in its first version (`inferred`).

| Event | With | Answers |
|---|---|---|
| `app_open` | first open or not, version, platform | D1, D7, D30 |
| `load_finished` | seconds | Do players leave before the game starts? |
| `tutorial_step` | step name | Where the first session loses people |
| `first_win` | seconds since first open | How long the good part takes to arrive |
| `level_end` | level, won or lost, cause, seconds | Difficulty spikes, unfair losses |
| `session_end` | seconds, last screen | What players see when they stop |
| `character_event` | type: named, grew, died, inherited | Whether the attachment system is used |
| `currency_change` | amount, source or sink name | Whether the economy balances |
| `offer_seen`, `purchase_done` | offer name | What people buy, and after what |

Use the names the game already has if it logs something similar. Send no names, emails or free text, and follow the
consent rules of the platform. For a game likely to be played by children, check the store's rules on analytics first.

For an **offline or paid game** without analytics, use the store's reports: median play time, how many players reach each
achievement, refund rate and reviews. D1 isn't a goal for a game with an end.

## Small numbers

With few players a rate jumps around by chance. This is arithmetic (the usual 95% margin for a share), not a source:

| New players | A measured D1 of 22% really means about |
|---|---|
| 100 | 14% to 30% |
| 400 | 18% to 26% |
| 1,000 | 19% to 25% |

So a small game can't see a two-point change. Watch five people play, and look for large breaks in the funnel.

## Mobile, all genres

Median means half of the games are below. Data for 2025 from 16,262 mobile games with at least 1,000 monthly players
([GameAnalytics, 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-27-2026-mobile-pc-benchmarks_compressed.pdf), measured).

| 2025 data (GameAnalytics, 2026) | Median game | Top 25% |
|---|---|---|
| D1 | about 22% | just above 30% |
| D7 | just under 4% | 6–7% (read from a [summary, 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-20-Mobile_retention_benchmarks_2026.pdf)) |
| D30 | 0.68–0.79% | 1.6–1.8% |
| Session length | 3.1–3.5 minutes | about 5.2 minutes |
| Play time a day | about 12 minutes | 22–24 minutes |

The median game had 3.8–3.9 sessions a day (GameAnalytics, 2026, measured).

## PC

Data for 2025 from 3,582 PC games with at least 100 monthly players (GameAnalytics, 2026, measured, linked above).

| 2025 data (GameAnalytics, 2026) | Median game | Top 25% |
|---|---|---|
| D1 | about 9% | 15–16% |
| D7 | 1.7–1.8% | not noted |
| D30 | about 0.3% | not noted |
| Session length | about 18 minutes | not noted |
| Play time a day | 32–33 minutes | not noted |

## By genre and by phone system

The 2026 report has no split by genre. The latest one with a method covers 2024, 11,600 mobile games
([GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf), measured).

| 2024 data (GameAnalytics, 2025) | Value |
|---|---|
| Median D28, card | 2.9–3.2% |
| Median D28, casual | 0.65–0.75% |
| Median D28, role playing | 0.39–0.47% |
| D1 of the top 25%, iOS | 31–33% |
| D1 of the top 25%, Android | 25–27% |

## How to compare without fooling yourself

- **Same platform, year, percentile and day.** D28 and D30 are different numbers.
- **Don't draw a trend from the two reports.** The median D1 was about 18% in 2024 data (GameAnalytics, 2025) and about
  22% in 2025 data (GameAnalytics, 2026), but the set of games probably changed (`inferred`).
- **"Median D1 is 26–27%"** appears in many articles. In the report it is the top 25% (2024 data, GameAnalytics, 2025).
- **The benchmark isn't a goal.** It says what is typical, not what earns money. Compare the game with itself: this
  version against the last one.
- **Expect different players from different places.** People from an advert and people from a friend's link behave
  differently, so split by source before you blame a version (`inferred`).

## Numbers we don't have

No source with a method was found for: the share of players who pay, revenue for each daily player, or either of them by
genre; a target tutorial completion rate; the best number of notifications; the effect of a legacy system on retention.
Blog tables exist and contradict each other. Write "no reliable number" and measure the game itself.
