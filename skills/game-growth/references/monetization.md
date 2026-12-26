# What players pay for

## Contents

1. Choose what to sell
2. Choose the model
3. Currency
4. Ads
5. Things we don't recommend
6. Store rules
7. Law
8. What went wrong elsewhere

## 1. Choose what to sell

1. Write down what players love in this game: the hunt, the bond with a character, winning by skill, the look of their
   farm.
2. Cross out everything that lets a buyer skip that or makes it unfair for others.
3. Sell from what is left: more of the game, a look, comfort, or support for the developer.

| Players love | Good to sell | Don't sell |
|---|---|---|
| Levels and puzzles | More levels, one full unlock | Solutions as the main product, lives |
| A character | Looks, extra stories | The character's survival, a finished bond |
| Loot and discovery | More places to explore, storage that isn't made painful first | The loot itself |
| Fair competition | Looks, spectator or club features | Any advantage |
| Building and decorating | Themed sets | A wait that exists only to be skipped |

This table is our judgement (`inferred`). The reason behind it: two well-known games removed their shops because buying
replaced the fun (section 8).

A finished purchase should feel good the next day. Show the price in real money, ask for confirmation, and make it easy
to get purchases back on a new device.

## 2. Choose the model

We found no source that compares these models, so the whole table is `inferred`. Say that in the report.

| Model | Fits | Needs | Goes wrong for a small team when |
|---|---|---|---|
| Paid once | Finished, crafted games; PC and console | People who know about it before release | Nobody finds it; on phones few pay up front |
| Free, one unlock | Mobile puzzle, story, arcade | A good free part and one clear offer | The free part is enough, or ends before players care |
| Free, in-app purchases | Deep progress, months of play | Many players, analytics, constant tuning | There are few installs, so very few buyers |
| Rewarded ads (the player chooses to watch) | Casual mobile games with a repeatable reward | Volume and a reward worth wanting | Traffic is low, or the reward replaces a purchase |
| Full-screen ads between levels | Very casual mobile games | High volume, natural breaks | Players leave before the ads pay |
| Subscription | Content that keeps coming | Something new all the time | The content stops |
| Season or battle pass | Games people play every day | A fixed content schedule | One person has to keep the schedule |
| Looks only | Games where others see you | Art, and an audience in the game | The game is single-player or small |
| Expansion | A paid game that already has fans | Enough owners | The base game sold little |

Shortcuts:

- The game has an end and little replay: paid once, or free with one unlock.
- One person makes it: no season pass and no subscription.
- Few installs expected: don't depend on ads or small purchases, because only a small part of players ever pays.
- Steam: no ads of any kind ([Steamworks, checked 2026-12](https://partner.steamgames.com/doc/marketing/advertising), official).

**Prices.** We found no solid evidence for beginners. Start with few products at normal store price steps and compare
with games of the same size and genre in the store. Never quote a target share of paying players: blog tables disagree
widely and give no method.

## 3. Currency

Use a currency only if the game needs one. Start with one that is earned by playing. Add a bought one only when there is
a clear reason (`inferred`).

1. List every **source** (what gives currency) and every **sink** (what takes it), with the amount and `file:line`.
2. Work out earned and spent for one session, then for days 1, 7 and 30. A small table is enough before release
   (`inferred`).
3. Far more sources than sinks: the game gets easy and nothing is worth buying. Far more sinks: it feels like a
   punishment ([Unity guide, checked 2026-12](https://unity.com/how-to/what-is-in-game-economy-guide-part-1), expert).
4. After release, track earned against spent without the bought currency. A lasting surplus means players need more to
   spend on, or should earn less
   ([Android Developers Blog, 2015](https://android-developers.googleblog.com/2015/10/virtual-currency-sources-and-sinks.html?hl=en), expert).

Bought currency must not expire on Apple's stores
([Apple 3.1.1, checked 2026-12](https://developer.apple.com/app-store/review/guidelines/), official). Don't sell packs
that always leave a useless rest.

## 4. Ads

- Full-screen ads only at a natural end. Never at launch, never when a level starts, none in the first session
  (the first-session part is `inferred`).
- Rewarded ads only when the player asks for them. When there is enough traffic, compare purchases with and without them:
  one experiment reports 36.7% fewer purchases of a speed-up item and no significant change in total purchases
  ([Cai et al., n.d., seen 2026-12](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7481618), weak: seen in a search result, page not opened).
- An observation of 99,620 players in 21 mobile games found no significant link between ads in the first session and
  later play ([Burns, Roseboom & Ross, 2016](https://cdn.aaai.org/ojs/12906/12906-52-16423-1-2-20201228.pdf), measured).
  Most of these players saw no such ad, so it doesn't prove that many ads are safe.
- "Players who watch ads stay longer" is a correlation: players who like the game watch more ads.

## 5. Things we don't recommend

| Mechanic | Why not | Honest replacement |
|---|---|---|
| Paid random rewards (loot box, gacha) | In a survey of 7,422 players, spending on them was linked with problem gambling far more strongly than other purchases; the cause is unknown ([Zendle & Cairns, 2018](https://eprints.whiterose.ac.uk/139116/1/journal.pone.0206767.pdf), measured) | Sell the item itself; keep random rewards for play, never for money |
| Fake countdown, "only today" that returns tomorrow | A review names limited-time offers and price anchors as nudges that push people to buy ([Close & Lloyd, 2021](https://www.gambleaware.org/media/inochmdq/gaming_and_gambling_report_final.pdf), expert) | A permanent offer, or a real event with a real end |
| Guilt or a suffering character | See "Lines not to cross" in `references/characters-and-legacy.md` | A friendly note about what is ready |
| Prices hidden behind currencies | EU consumer authorities ask for clear prices and no pressure to buy currency ([European Commission, 2025](https://commission.europa.eu/news-and-media/news/european-commission-hosts-stakeholders-talks-application-cpc-networks-key-principles-games-virtual-2025-06-03_en), official) | Show the real price next to every item |
| One-press purchase without confirmation | Part of the case that cost Epic $245M in refunds ([FTC, 2023](https://www.ftc.gov/node/80648), official) | A confirmation, and a way to undo |
| Pain first, relief for money (waits, full bags, sudden difficulty) | Sells the absence of a problem the developer made (`inferred`) | Fix the pain; sell more of the good part |

These sell in the short term, and an owner may point to a big game that uses them. Name the trade: a small developer
carries the refund, rating and legal risk without that game's volume (`inferred`).

If a game already has paid random items and the owner keeps them for now, the least is: odds shown before the purchase,
no sale to children, the price in real money, and a way to buy the item directly.

## 6. Store rules

All official, checked 2026-12. Open the page again before you give advice on it.

**Apple** ([App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/), 2026)

- 3.1.1: unlocks, levels and currency use in-app purchase, with a way to restore. Odds of paid random items are shown
  before the purchase.
- 3.1.2: a subscription gives lasting value and runs for at least 7 days.
- 2.5.18: ads that interrupt are marked as ads and have a clear way to close or skip.
- 1.3 and 5.1.4: apps for children have strict limits on ads, analytics, links and purchases.

**Google Play** (2026)

- In-app purchases use Play billing unless a listed alternative program applies, and odds are shown before random items
  are bought ([payments](https://support.google.com/googleplay/android-developer/answer/9858738), 2026).
- No unexpected full-screen ads, for example at the start of a level, and none that can't be closed after 15 seconds;
  rewarded ads that the player chooses are exempt
  ([ads](https://support.google.com/googleplay/android-developer/answer/9857753), 2026).
- For children: only certified ad SDKs, no interest-based ads and no full-screen ad at launch
  ([Families](https://support.google.com/googleplay/android-developer/answer/9893335?hl=en), 2026).

**Steam** (2026)

- No ads and no rewards for watching ads ([advertising](https://partner.steamgames.com/doc/marketing/advertising), 2026).
- In-game purchases go through Steam's own system
  ([microtransactions](https://partner.steamgames.com/doc/features/microtransactions), 2026).

Links to payment outside the store, and the fees on them, are still changing in the US and the EU. Don't state a fee from
memory or from this file; read the store's page that day.

## 7. Law

Not legal advice. These are the cases and texts we opened.

- **US.** Epic paid $245M in refunds over confusing purchases and charges by children without a parent's consent, and a
  separate $275M penalty over children's privacy ([FTC, 2023](https://www.ftc.gov/node/80648), official). The FTC's
  proposed order for Genshin Impact had $20M, no loot boxes for players under 16 without a parent's consent, and shown
  odds ([FTC, 2025](https://ftc.gov/business-guidance/blog/2025/01/level-tips-businesses-ftcs-settlement-genshin-impact-developer-hoyoverse),
  official; allegations and a settlement, not a court finding).
- **EU.** The consumer authorities published the principles in section 5 in 2025. The Digital Fairness Act is only a **proposal**: it would turn paid
  random rewards off for children and require real-money prices
  ([Pinsent Masons, 2026](https://www.pinsentmasons.com/out-law/analysis/digital-fairness-act-proposal-puts-video-game-monetisation-models-in-focus), expert).
- **UK.** In a study for the government, 45.2% of the surveyed children had spent money on random rewards or their
  currency within a year
  ([DCMS, 2026](https://www.gov.uk/government/publications/understanding-player-experiences-of-loot-box-protections/understanding-player-experiences-of-loot-box-protections-report),
  measured, not a representative sample).
- **Not verified here:** age ratings, US children's privacy rules in detail, and national rules such as those of Brazil,
  Belgium, the Netherlands, Turkey, Germany, China, Korea and Japan. If the game sells there and has paid random items or
  young players, list this as a check before release.

If children are likely players: no paid random items, no behaviour-based ads, an age screen that doesn't push toward an
answer, and a parent's step before any purchase.

## 8. What went wrong elsewhere

- **Battlefront II**: EA switched off all purchases hours before release after anger about bought advantages
  ([TechCrunch, 2017](https://techcrunch.com/2017/11/16/hours-before-launch-ea-strips-micro-transactions-from-star-wars-battlefront-ii/), measured event).
- **Shadow of War**: buying orcs weakened the system that made orcs personal; the market, the gold and the loot boxes
  were removed ([PC Gamer, 2018](https://pcgamer.com/middle-earth-shadow-of-war-is-ditching-loot-boxes), measured event).
- **Diablo III**: both auction houses were closed because players played the market and not the game
  ([PCGamesN, 2015](https://pcgamesn.com/diablo-iii/it-took-20-minutes-for-blizzard-to-decide-to-kill-the-diablo-3-auction-house), expert).
- **A fair example, Path of Exile**: sells looks only, grew out of supporter packs, and declined to offer very expensive
  packs when buyers seemed to overspend
  ([Game Developer, 2014](https://gamedeveloper.com/business/the-mechanics-and-ethics-of-free-to-play-in-i-path-of-exile-i-), expert).
  It is an online game with many players, so its model doesn't carry over to a small offline game.
