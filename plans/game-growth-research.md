# Research for `game-growth`

Collected on 2026-12-26 by three `researcher` agents, for `plans/game-growth-skill.md`. Labels: **measured** (sample or
method given), **official** (store or regulator page), **expert** (a developer's or lawyer's statement), **weak**
(secondary, small, vendor or old). "Snippet only" means nobody opened the page. The pages went through a summarising
fetch tool, so open the page before you quote it word for word.

## Read this first: corrections and additions

These were checked by hand after the agents finished. Where they disagree with a part below, these win.

**Retention benchmarks.** The primary report was read as a PDF: [GameAnalytics, 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-27-2026-mobile-pc-benchmarks_compressed.pdf),
data for calendar year 2025, 16,262 mobile games with at least 1,000 monthly users, and 3,582 PC games with at least 100.
All of these are measured.

- Mobile, median game: D1 about 22%, D7 just under 4%, D30 0.68-0.79%. Top 25%: D1 just above 30%, D30 1.6-1.8%.
- Mobile, median game: sessions of 3.1-3.5 minutes, 3.8-3.9 sessions and about 12 minutes a day. Top 25%: sessions of
  about 5.2 minutes, 22-24 minutes a day. The "5-6 minutes" and "22 minutes" in Parts A and C are 2024 data.
- PC, median game: D1 about 9%, D7 1.7-1.8%, D30 about 0.3%, sessions of about 18 minutes, 32-33 minutes a day. Top 25%:
  D1 15-16%.
- The 2026 report has no split by genre. The latest genre figures with a method are the D28 medians in Part C, section 5.
- "Median D1 is 26-27%" in many articles is the top 25% of the 2025 report, not the median.

**Inheritance the player controls.** Read in full: [Scott Brodie on Hero Generations, 2015](https://gamedeveloper.com/design/game-design-deep-dive-making-babies-in-i-hero-generations-i-)
(expert). A hero ages one year per step and has to find a mate before dying; the child is generated from both parents.

- Hidden random inheritance "did not go over well": players were angry to lose a trait they had worked for and felt the
  game had taken something from them.
- The fix was a card game: heritable traits lie face down and the player turns over a set number. Players then felt they
  owned the result and blamed their own picks. Blind picking still felt too random, so some traits reveal cards.
- The hardest part was removing properties. Character stats went down to about four and traits to two per hero; with
  few, connected stats each loss had bigger consequences. Variety went into looks (about 25 configurable parts).
- What passes on: traits, heirlooms and buildings in the world. The aim was to keep the stakes of permadeath without the
  feeling of a huge loss, and to make a life's choices shape the next character.
- [His earlier design summary](https://gamedeveloper.com/design/the-design-philosophy-of-hero-generations) (expert):
  keep each life short, so the player sees the long-term effect of a choice soon, and let the world remember.
- Limits: written at release by the designer. The first web version was, in his words, commercially unsuccessful.

**Snippet only, from a last search.** Football Manager's studio says it can be hard to stay immersed once only generated
players remain, though many players enjoy scouting them ([Inven Global](https://www.invenglobal.com/articles/27990/from-ui-rollback-to-tactical-overhaul-how-fm27-reclaimed-its-core)).
Kynseed passes some traits on and replaces others in "black sheep" children ([Siliconera](https://www.siliconera.com/kynseed-developers-talk-creating-legacies-death-farming/)).

**Still without evidence.** Say so in the skill instead of filling the gap: whether legacy systems raise retention; ad,
paywall or account timing in the first session; payer share and revenue per user by genre; energy systems, seasons and
comeback gifts for small teams; pricing; halls of fame and shareable life summaries.

## Part A: core loop, first session and retention

### 1. Core loop

- A loop is: mental model, action, system feedback, updated model, repeat. An arc is used once, and its payload is the content (story, cutscene). Loops nest at several frequencies. — expert opinion — [Daniel Cook, 2012](https://lostgarden.com/2012/04/30/loops-and-arcs/)
- Test: remove missions, puzzles and narrative and see whether the remaining loops stand on their own. Arc-heavy games need a content treadmill; loop-heavy games suit long-term play. — expert opinion — [Cook, 2012](https://lostgarden.com/2012/04/30/loops-and-arcs/)
- Break the game into "skill atoms" (decision, action, simulation, feedback, modeling) and define them before writing code. — expert opinion, snippet only — [Cook, 2021](https://lostgarden.com/2021/03/13/the-chemistry-of-game-design-2/)
- Beginner vocabulary (inferred, common convention, no source opened): moment loop (seconds: the verb and its feedback), session loop (minutes: a goal and its reward), long-term loop (days: progression, collection, mastery).
- Fun check before meta systems (inferred, no measured source found): give a grey-box build to 5 or more strangers, explain nothing, and record whether they restart or keep playing unprompted and whether they can say what they were trying to do. Add meta only after that passes.
- Mobile session length, 2024 data: median 5–6 min, top 25% 8–9 min; median 4 sessions and about 22 min of play per day. Midcore typically 10–15 min. — measured (11,600 games) — [GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)

### 2. First session

- Tutorial value depends on complexity. In a multivariate test with more than 45,000 players, context-sensitive tutorials in the complex, unfamiliar game (Foldit) gave 29% more play time and 75% more levels than none. In two familiar-genre web games they showed no gain in time or levels. Return rate did not improve in Foldit. — measured — [Andersen et al., 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)
- In Foldit, teaching at the moment of need beat an up-front manual: 16% more time, 40% more levels. — measured — [same, 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)
- Forcing actions (blocking or "stencil" tutorials) gave no meaningful gain over skippable ones in any of the three games. — measured — [same, 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)
- Limits of that study: free web and research puzzle games, not paid or mobile titles. — measured — [same, 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)
- Funnel every step, including invisible ones such as asset loading. One customer's biggest drop was during loading; after making the tutorial lighter and faster, D1 rose 10% (relative or points not stated). Suggested tutorial pass rate: 70–80%. — weak (vendor's own tool, no sample) — [Matveev/devtodev, 2017](https://gamedeveloper.com/business/how-to-optimize-the-tutorial-for-your-game)
- Iterating from a no-tutorial build to a just-in-time, story-driven tutorial gave a 90% pass rate and better D1 (no D1 figure, no control). Testers from outside the target audience were used. — weak (vendor case study, undated) — [PlaytestCloud/Nitro Games](https://start.playtestcloud.com/case-studies/nitro-games)
- "If value isn't clear in the first 5–15 minutes, players churn." — weak (opinion on a summary slide) — [Balancy carousel, 2026](https://investgame.net/wp-content/uploads/2026/01/2026-01-20-Mobile_retention_benchmarks_2026.pdf)
- Steam demos: median playtime rose with revenue tier: 7, 18, 38, 65 min (130 demos surveyed, 62 released; developer-reported; correlation only). — weak — [How To Market A Game, 2022](https://howtomarketagame.com/2022/10/26/what-is-a-good-median-play-time-for-a-demo-benchmark/)
- Push permission: ask after a meaningful action, with an in-game explanation first. Flaregames reported doubled opt-ins (before/after, not an A/B test). — weak, snippet only (page returned 403) — [Flaregames](https://medium.com/flaregames-blog/encouraging-mobile-gamers-to-opt-in-for-push-notifications-3dde706bc8c7)
- Account, ad and paywall timing: no measured source found. Delaying all three until after the first win is a default (inferred), to be A/B tested.

### 3. Reasons to return

**Open goals and progression** (most genres)
- Layered goals (levels, unlocks, missions) plus fresh content are the standard advice; a D7 drop suggests weak core or motivation, a D28 drop weak content pacing. — weak (vendor advice) — [GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)

**Daily puzzle** (puzzle, word; works with no monetization)
- Wordle: one puzzle a day, a few minutes, a shared word that starts conversation, and a spoiler-free emoji share. — expert opinion (creator's GDC talk as reported) — [Game Developer, 2022](https://www.gamedeveloper.com/marketing/josh-wardle-reflects-on-the-the-unconventional-road-to-wordle-s-success)
- Backfires (inferred): content that does not suit a shared daily seed, or players who want long sessions.

**Streaks** (daily-habit games). Evidence is mostly from Duolingo, a learning app.
- Making the streak need just one lesson, separate from the daily goal: D14 retention +3.3%, DAU +1%, learners on a streak +10.5% (relative, A/B test). — measured — [Duolingo, 2020](https://blog.duolingo.com/improving-the-streak)
- Allowing two Streak Freezes: DAU +0.38% relative. A milestone animation: new-learner D7 +1.7%. — measured (vendor's own A/B, sample not given) — [Duolingo, 2022](https://blog.duolingo.com/how-duolingo-streak-builds-habit)
- Breaking a streak is especially demotivating. Offer repair options and do not highlight the break. — expert opinion (researcher interview about lab studies; samples not given) — [UDaily on Silverman, 2024](https://udel.edu/udaily/2024/march/power-of-streaks-motivation-jackie-silverman); paper: [Silverman & Barasch, JCR 2023](https://udspace.udel.edu/items/42ce576b-8e1f-429a-8541-e29e48dbcfbb) (snippet only)

**Offline progress** (idle, incremental, tycoon)
- Caps on offline earnings pressure players to return, yet well-made games without caps still retain well. Offer exponential cost growth as a soft limit, and new mechanics at milestones and prestige resets. — expert opinion, no figures — [Pecorella, GDC 2016](https://www.slideshare.net/slideshow/idle-chatter-gdc-2016-59734260/59734260)

**Comeback** (any game with timers or progression)
- A rest bonus works better than a fatigue penalty. WoW beta players hated XP dropping from 100% to 50%; Blizzard relabeled it 200% falling to 100%, same mechanic. — expert opinion (developer account) — [Game Developer on Rob Pardo, 2010](https://www.gamedeveloper.com/game-platforms/gdc-blizzard-s-core-game-design-concepts)
- Welcome-back gifts and reactivation campaigns: only vendor claims found, no measured lift. — weak, snippet only

**Energy systems, events and seasons, push, social**
- Energy and timers can shift play from wanting to anxiety. Idle retention degrades when long timers dominate. — weak, snippet only — [DEV Community](https://dev.to/sam_novak_574b07811e18495/when-monetization-kills-retention-real-post-mortems-on-failed-game-economy-design-17m5), [PocketGamer.biz](https://www.pocketgamer.biz/deconstructing-a-100m-idle-game-what-5-years-of-gold-and-goblins-reveals-about-live-ops-and-retention/)
- Events and seasons: recommended to avoid repetition, but each one is an ongoing content cost for a solo developer (inferred). — weak — [GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)
- More daily notifications correlate with higher opt-out in games. — weak, snippet only (403) — [Google Play Dev](https://medium.com/googleplaydev/optimizing-notifications-in-games-5efd6ba89701)
- Social: relatedness independently predicted enjoyment and intended future play among MMO players. — measured (survey, n=730) — [Ryan et al., 2006](https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf)

**Premium and offline single-player**: no daily-return mechanic is required. Optimize for reaching the good part, finishing and word of mouth (inferred).

### 4. Motivation theory

- Self-determination theory: autonomy and competence were associated with enjoyment and preference for future play in experiments (studies 1–3); in study 4 autonomy, competence and relatedness each predicted intended future play. Effects on future play were modest (R² = .10; correlational). — measured — [Ryan, Rigby, Przybylski, 2006](https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf)
- Intuitive controls were linked to competence, autonomy and immersion. — measured — [same, 2006](https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf)
- Overjustification: across 128 experiments, expected tangible rewards reduced intrinsic motivation (engagement-contingent d = -0.40, completion -0.36, performance -0.28); positive feedback raised it (d = +0.33). Not game-specific, and earlier meta-analyses disputed it. — measured — [Deci, Koestner, Ryan, 1999](https://leeds-faculty.colorado.edu/dahe7472/deci%201999.pdf) (abstract page read)
- Quantic Foundry lists 12 motivations: destruction, excitement, competition, community, challenge, strategy, completion, power, fantasy, story, design, discovery. Self-reported sample that leans core PC/console and male (80.4% male in v2.4), English only. — weak, snippet only (site returned 403) — [Quantic Foundry](https://quanticfoundry.com/v24-sample/)
- Flow: GameFlow lists concentration, challenge, skills, control, clear goals, feedback, immersion, social; it was tested by expert review of only two strategy games. — weak, snippet only — [Sweetser & Wyeth, 2005](https://ntnu.no/wiki/download/attachments/197920535/GameFlow.pdf?api=v2)
- Bartle types came from discussion among experienced text-MUD players, not measurement. Do not use them to classify a casual audience (inferred). — expert opinion — [Ryan et al., 2006](https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf); later validity criticism: [Bamberg study](https://fis.uni-bamberg.de/handle/uniba/106679) (snippet only)

### 5. Benchmarks

Mobile, all genres, GameAnalytics SDK games:

| 2025 data | Median | Top 25% | Top 10% |
|---|---|---|---|
| D1 | ~22% | ~31% | ~40% |
| D7 | ~4% | 6–7% | 11–12% |
| D30 | ~0.7% | 1.6–1.8% | ~4% |

- Sample: 16,262 games with at least 1,000 MAU. — measured — [GameAnalytics 2026 charts in Balancy summary](https://investgame.net/wp-content/uploads/2026/01/2026-01-20-Mobile_retention_benchmarks_2026.pdf), [Game Dev Reports, 2026](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game). The primary PDF exceeded the 10 MB fetch limit and was **not read**.
- **Why "22% vs 26–27%":** in the 2025 report (2024 data, 11,600 games), 26–28% is the **top 25%**, not the median. Its median chart sits at about 17.5–19% and bottom 25% at 10–11.5%. Articles calling 26–27% a median mislabel it. — measured (report pp. 4, 6) — [GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)
- Same report: iOS top-25% D1 31–33% vs Android 25–27%; D7 median 3.4–3.9%, top 25% 7–8%; D28 median about 1%, top 25% about 3%. Board, card and puzzle retain best. — measured — [same](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)
- **Use for a small developer:** compare with the 2026 median (D1 22%, D7 4%) as "typical" and top 25% (31%, 7%) as "good". These are not profitability targets. (inferred)
- Genre ranges online are unreliable. One "2026" article claims puzzle D1 38–48% from its own client experience with no sample, above GameAnalytics' top 25% for all games. — weak — [Game Tactics, 2026](https://www.gametactics.io/blog/mobile-game-retention-benchmarks)
- PC (3,582 games, at least 100 MAU): D1 top 25% 15–16%; D30 top 10% about 2.5%; median session 18 min; median daily play 32–33 min. — measured, secondary transcription — [Game Dev Reports, 2026](https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game)
- Premium/Steam substitutes for D1: median playtime (Steamworks), achievement funnel, refund rate. Refunds are automatic under 2 hours played and within 14 days. — weak, snippet only — [Steam refunds](https://store.steampowered.com/steam_refunds)
- One Steam achievement study (412 games) found median completion 10%, mean 14%. — weak, snippet only, old — [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-319-66715-7_65)

### 6. Failures

1. **Diablo III auction house (2012–13).** Over 50% of players used it regularly; easy acquisition undercut the loot chase and focus on the game. The former game director said it "really hurt the game." — expert opinion — [PC Gamer, 2013](https://pcgamer.com/diablo-3-auction-house-jay-wilson)
2. **On-demand help button (Refraction).** Versus no help: 12% fewer levels, 15% less play time. In Hello Worlds, return was about 3 points lower. Help features need testing too. — measured — [Andersen, 2012](https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf)
3. **WoW fatigue penalty (beta).** See Comeback above: a penalty framing drew strong rejection. — expert opinion — [Game Developer, 2010](https://www.gamedeveloper.com/game-platforms/gdc-blizzard-s-core-game-design-concepts)
4. **Clash Royale Season Shop removal (about 2025).** Core players lost trust and review-bombed the game; Supercell says engagement still improved. Removing something players earn from has a trust cost even when metrics rise. — expert opinion — [mobilegamer.biz](https://mobilegamer.biz/how-did-we-misjudge-this-so-badly-what-supercell-learned-from-its-fierce-clash-royale-community/)

### Rules of thumb for the skill

(All inferred from the evidence named.)
1. If the core loop is not fun with no rewards, menus or story, then fix it before adding meta systems (Cook §1; Deci §4).
2. If mechanics are familiar to the genre, then build discoverable first levels instead of a long tutorial (Andersen).
3. If a mechanic is unfamiliar, then teach it when first needed, not in an up-front manual (Andersen).
4. If tempted to force taps, then keep the tutorial non-blocking unless testing shows otherwise (Andersen).
5. If shipping onboarding, then log every step from app launch, including loading (devtodev).
6. If adding any help or tutorial feature, then compare it with a version without it when traffic allows (Refraction).
7. If adding a streak, then make the daily requirement tiny, add freeze or repair, and never shame a break (Duolingo, Silverman).
8. If limiting play (energy, fatigue), then frame the return as a bonus, not a punishment (WoW).
9. If the game is idle or incremental, then make absence pay and avoid harsh offline caps (Pecorella).
10. If rewarding something players already enjoy, then prefer feedback on skill and unexpected rewards over "do X to get Y" (Deci).
11. If a system lets players skip the loop (buying or trading past it), then reject it or gate it (Diablo III).
12. If there is no live team, then prefer daily seeds and replayable loops over seasons (Cook, Wardle).
13. If the game is premium, then track median playtime and where achievements drop off, not D1.
14. If comparing retention, then match platform, year, percentile and D28 vs D30 first (GameAnalytics).
15. If removing a feature players earn from, then announce it and replace the value (Clash Royale).

### Contradictions and gaps

- The 2025 median D1 (~18%) is below the 2026 median (~22%), although the 2026 summary says retention declined. Sample and inclusion rules likely changed (inferred); do not chart the two years together.
- 2025 report: session median 5–6 min, top 25% 8–9. A secondary 2026 summary gives top 25% as ~5.2 min. Unresolved; verify against the primary PDF.
- D28 top 25% of ~3% (2024) and D30 top 25% of ~1.7% (2025) are different metrics and years.
- Tutorials helped a lot in one game and not or negatively in others, so "always have a tutorial" is unsupported.
- Not opened: AppsFlyer, Adjust, Unity and Mistplay benchmarks; the GameAnalytics genre tables; a full 2026 primary report.
- No good evidence found for: ad, paywall or account timing; comeback flows; push frequency experiments; energy A/B tests; events and seasons; time-to-first-fun; validating fun before meta.

### Sources opened

- https://investgame.net/wp-content/uploads/2026/01/2026-01-20-Mobile_retention_benchmarks_2026.pdf (all 8 pages; third-party summary)
- https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf (pp. 3–12)
- https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game
- https://grail.cs.washington.edu/wp-content/uploads/2015/08/andersen2012tio.pdf (full)
- https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf (pp. 1–2, 12–15)
- https://leeds-faculty.colorado.edu/dahe7472/deci%201999.pdf (p. 1)
- https://blog.duolingo.com/improving-the-streak
- https://blog.duolingo.com/how-duolingo-streak-builds-habit
- https://udel.edu/udaily/2024/march/power-of-streaks-motivation-jackie-silverman
- https://lostgarden.com/2012/04/30/loops-and-arcs/
- https://www.slideshare.net/slideshow/idle-chatter-gdc-2016-59734260/59734260
- https://gamedeveloper.com/business/how-to-optimize-the-tutorial-for-your-game
- https://start.playtestcloud.com/case-studies/nitro-games
- https://howtomarketagame.com/2022/10/26/what-is-a-good-median-play-time-for-a-demo-benchmark/
- https://www.gamedeveloper.com/marketing/josh-wardle-reflects-on-the-the-unconventional-road-to-wordle-s-success
- https://www.gamedeveloper.com/game-platforms/gdc-blizzard-s-core-game-design-concepts
- https://pcgamer.com/diablo-3-auction-house-jay-wilson
- https://mobilegamer.biz/how-did-we-misjudge-this-so-badly-what-supercell-learned-from-its-fierce-clash-royale-community/
- https://www.gametactics.io/blog/mobile-game-retention-benchmarks

## Part B: characters, growth and legacy

### 1. Attachment

- Lewis et al. built a character attachment scale; a later paper lists control over the avatar and responsibility for its needs among the dimensions (others: identification, suspension of disbelief) — weak, snippet only and as cited in Erb et al. — [Lewis, Weber & Bowman, 2008](https://pure.ewha.ac.kr/en/publications/they-may-be-pixels-but-theyre-my-pixels-developing-a-metric-of-ch/)
- Attachment has seven forms: Cool and Capable, Respected Nemesis, Admired Paragon, Crush, Concern for one's Protégé, Sympathetic Alter Ego, Trusted Close Friend — measured (online survey, 213 players), but snippet only, the full text was blocked — [Bopp et al., 2019](https://research.aalto.fi/en/publications/exploring-emotional-attachment-to-game-characters/)
- Mass Effect fans tied attachment to Tali's personality (sweet, shy, brave) and to the relationship with Garrus. They changed play because of it (armour colours, who to save, who to send) — measured, qualitative (4 forum threads, about 70,000 replies, self-selected fans) — [Burgess & Jones, 2020](https://gamestudies.org/2001/articles/burgessjones)
- In The Last of Us Part II, forcing a switch to a disliked character broke satisfaction for some players and deepened it for others. New attachment formed through the new character's relationships and visible vulnerability (fear of heights). Players who saw the old hero as "me" resisted more — measured (12 interviews) — [Erb, Lee & Doh, 2021](https://www.frontiersin.org/articles/10.3389/fpsyg.2021.709926/pdf)
- Customising an avatar raised identification (about 4.1 vs 2.6; β=.651). This study did not measure play time — measured (317 recruited, 259 analysed) — [Birk & Mandryk, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6329434)
- **Playing longer:** the same paper reports earlier work in which customisation increased free-choice time, and reduced attrition over a 3-week breathing exercise — weak here (cited, originals not opened; the second is not an entertainment game) — [Birk & Mandryk, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6329434)
- **Enjoyment:** identification is proposed to raise intrinsic motivation — weak, snippet only — [Birk et al., 2016](https://researchr.org/publication/BirkABM16)
- IKEA effect: people value what they built, only if they finished it; destroying or failing to finish it removed the effect — measured (4 studies, physical objects, not games; abstract read) — [Norton, Mochon & Ariely, 2012](https://dash.harvard.edu/bitstream/handle/1/12136084/norton%20mochon%20ariely%20third%20round[1].pdf)

### 2. Characters on a small budget

- A simulation should be rich enough to produce stories and simple enough to observe. RimWorld gives colonists readable traits, skills, personalities and family ties, and shows just enough to guide imagination. Unnoticed simulation detail is wasted — expert opinion — [Game Developer on Sylvester, 2016](https://gamedeveloper.com/design/how-i-rimworld-i-fleshes-out-the-i-dwarf-fortress-i-formula)
- Darkest Dungeon: stress is a visible number; at 100 a hero gets an Affliction or a Virtue. Class-specific barks signal personality and warn of behaviour, lasting quirks accumulate, and heroes repeat patterns, which forms individual histories — expert opinion — [Bourassa & Sigman, 2015](https://gamedeveloper.com/design/game-design-deep-dive-i-darkest-dungeon-s-i-affliction-system)
- Wildermyth: generated histories give quest hooks; personalities decide who loves or hates whom; heroes visibly grey and wrinkle; comic panels were chosen as cheap and flexible. It is not art-cheap: each class needs over 700 art pieces — expert opinion — [Worldwalker interview, 2019](https://turnbasedlovers.com/10-turns-interview/with-wildermyth-developer)
- Nuzlocke players added a nicknaming rule to strengthen attachment, alongside permanent fainting — weak (wiki) — [Wikipedia, n.d.](https://en.wikipedia.org/wiki/Nuzlocke)
- In retellings, Stellaris players invented beyond the model, which the authors partly attribute to under-specified generated characters — measured, qualitative (50 posts collected per game, about 20 coded) — [Kreminski et al., 2019](https://mkremins.github.io/publications/EvaluatingViaRetellings)
- Solomon (XCOM): permadeath is what makes players attach to soldiers — expert opinion — [PCGamesN, 2017](https://pcgamesn.com/xcom-2/xcom-jake-solomon-interview)

### 3. Growth

- Optional secondary objectives (collectibles) could reduce play time, progress and return rate; objectives that reinforced the main goal avoided the harm — measured (A/B tests, over 27,000 players, two Flash games; abstract page) — [Andersen et al., 2011](https://grail.cs.washington.edu/projects/game-abtesting/fdg2011)
- **Onboarding:** tutorials raised play time by up to 29% in the most complex game and did not significantly help the two simpler ones — measured (over 45,000 players, 8 designs, 3 games) — [Andersen et al., 2012](https://grail.cs.washington.edu/projects/game-abtesting/chi2012/)
- Massive Chalice mixes nature (inherited traits) with nurture (mentors pass personality and experience) to discourage breeding a "super race"; recessive genes are hidden so players do not discard heroes over them — expert opinion — [Game Developer, 2015](https://gamedeveloper.com/design/multigenerational-mayhem-exploring-i-massive-chalice-i-s-bloodline-system)
- Rogue Legacy 2's designer: "Make everything have a trade-off!" In the first game, traits stopped being chosen once their surprise wore off. The sequel pays bonus gold for harsh traits; the one-health-point trait became the most popular — expert opinion — [Teddy Lee interview, n.d.](https://nintendo.com/whatsnew/indie-world-interview-rogue-legacy-2-game-designer-teddy-lee-talks-about-the-newly-available-heir)
- Fire Emblem Awakening's staff valued open-ended development: players can keep investing even when one level-up gives little — expert opinion — [Iwata Asks, n.d.](https://iwataasks.nintendo.com/interviews/3ds/fire-emblem/0/2)
- Vertical gear added after a "no grind" promise caused a backlash; ArenaNet answered that it was "not to create a gear treadmill" — weak (press) — [PC Gamer, 2012](https://www.pcgamer.com/arenanet-guild-wars-2-ascended-backlash)

### 4. Legacy and generations

| Game | Passes on | Lost | Why acceptable (inferred) | Problem | Source, label |
|---|---|---|---|---|---|
| Rogue Legacy | Bought gear, abilities, manor upgrades; choice of 3 heirs (up to 6) with traits | The character; unspent gold (paid to the gatekeeper) | Every run funds the next | Very hard start | [Wikipedia, n.d.](https://en.wikipedia.org/wiki/Rogue_Legacy), weak |
| Hades | Upgrades and story that advances on death | Run boons | Death is content | Kasavin's system is structure-specific | [Game Developer, n.d.](https://gamedeveloper.com/design/how-supergiant-weaves-narrative-rewards-into-i-hades-i-cycle-of-perpetual-death), expert opinion |
| Massive Chalice | Traits, mentor experience, named relic weapons | Heroes to age and death | Heirs replace them; relic carries history | Reads as eugenics early | [Game Developer, 2015](https://gamedeveloper.com/design/multigenerational-mayhem-exploring-i-massive-chalice-i-s-bloodline-system), expert opinion |
| Wildermyth | Heroes enter a Legacy pool, return young with some abilities, more with each playthrough | Current gear and age | The hero returns in a new story | Children exist, lineage is deliberately minor | [Interview, 2019](https://turnbasedlovers.com/10-turns-interview/with-wildermyth-developer), expert opinion |
| Umamusume | "Sparks" from 2 parents and grandparents: stats, aptitudes, skill hints, partly random, capped | The trained character's career ends | Retiree becomes a parent | Heavy randomness | [umamusu.wiki, n.d.](https://umamusu.wiki/Game:Inheritance), weak |

- Kasavin wanted to "take the pain out of dying and having to restart"; Hades picks pre-written events from run conditions (such as low health) so the game seems to notice — expert opinion — [Game Developer, n.d.](https://gamedeveloper.com/design/how-supergiant-weaves-narrative-rewards-into-i-hades-i-cycle-of-perpetual-death)
- Massive Chalice bloodlines grew out of ageing: offspring were the natural way to rotate the squad. Backer feedback replaced skull-and-bone relics with named heroic weapons — expert opinion — [Game Developer, 2015](https://gamedeveloper.com/design/multigenerational-mayhem-exploring-i-massive-chalice-i-s-bloodline-system)
- Crusader Kings: if the dynasty ends, the game ends, so the lineage is the true protagonist — weak, snippet only — [CK3 Dev Diary 1, n.d.](https://forum.paradoxplaza.com/forum/threads/ck3-dev-diary-1-dynasties-houses.1270519/)
- Football Manager: long saves can lose immersion once only generated players remain — weak, snippet only — [Inven Global, n.d.](https://www.invenglobal.com/articles/27990/from-ui-rollback-to-tactical-overhaul-how-fm27-reclaimed-its-core)

### 5. Loss and death

- DayZ: 77% rated consequential death 4 or 5 out of 5 for enjoyment; many who rated it 1 still called it essential. Some stopped playing for weeks after a death. Frustration was mostly about lost loot; **few reported grief for the character** — measured (1,704 responses, 98.4% male, mean age 23; alpha-era) — [Allison, Carter & Gibbs, 2015](https://minerva-access.unimelb.edu.au/bitstream/handle/11343/57076/AllisonCarterGibbs%20DayZ%202015%20OzCHI%20CAMERA%20READY.pdf)
- The clearly negative deaths were "meaningless" ones: bugs, or being killed without a chance to respond or learn — measured (same survey) — [same, 2015](https://minerva-access.unimelb.edu.au/bitstream/handle/11343/57076/AllisonCarterGibbs%20DayZ%202015%20OzCHI%20CAMERA%20READY.pdf)
- Solomon: turn-based play matters because in real time players would blame the game for a death — expert opinion — [PCGamesN, 2017](https://pcgamesn.com/xcom-2/xcom-jake-solomon-interview)
- Fire Emblem Awakening added Casual mode (defeated units return) despite internal opposition; staff new to the series found play difficult without it — expert opinion — [Iwata Asks, n.d.](https://iwataasks.nintendo.com/interviews/3ds/fire-emblem/0/2)
- Hades God Mode: 20% damage resistance, +2% per death, cap 80%, toggle any time — expert opinion (press with developer quotes) — [Inverse, 2021](https://inverse.com/gaming/hades-god-mode-interview)
- RimWorld softens wipes: raiders often steal or kidnap instead of killing all, and the storyteller eases off as population drops, giving a drawn-out decline — expert opinion — [Game Developer, 2016](https://gamedeveloper.com/design/how-i-rimworld-i-fleshes-out-the-i-dwarf-fortress-i-formula)

### 6. Story and memory

- The most common retellings were plain chronological accounts. Retellings with up to about three reversals felt most compelling; many more felt incoherent — measured, qualitative — [Kreminski et al., 2019](https://mkremins.github.io/publications/EvaluatingViaRetellings)
- Stellaris stories had more named characters than Civilization VI ones (maximum cast 14 vs 8) and were shared more relative to community size — measured, correlational — [same, 2019](https://mkremins.github.io/publications/EvaluatingViaRetellings)
- Deaths that leave nothing to recall or share are the meaningless ones — measured (authors' interpretation) — [Allison et al., 2015](https://minerva-access.unimelb.edu.au/bitstream/handle/11343/57076/AllisonCarterGibbs%20DayZ%202015%20OzCHI%20CAMERA%20READY.pdf)
- Carrying objects (named weapons) and returning heroes work as physical memory — inferred from the Massive Chalice and Wildermyth sources above.
- I found no evidence on halls of fame, epitaphs, albums or shareable life summaries.

### 7. Ethics

- Loot box spending correlates with problem gambling (η²=.054), far more than other in-game purchases (η²=.004); direction of cause unknown — measured (survey, n=7,422) — [Zendle & Cairns, 2018](https://eprints.whiterose.ac.uk/139116/1/journal.pone.0206767.pdf)
- The FTC alleged Genshin Impact misled on odds and cost and unfairly sold loot boxes to children and teens. Proposed order: $20M, no loot box sales under 16 without parental consent, odds disclosure, direct-money purchase option alongside virtual currency. Allegations, not a court finding — expert opinion (regulator) — [FTC, 2025](https://ftc.gov/business-guidance/blog/2025/01/level-tips-businesses-ftcs-settlement-genshin-impact-developer-hoyoverse)
- Guilt-trip farewells: 37% of 1,200 goodbyes in companion apps used manipulation; it raised post-goodbye engagement up to 14x, but also anger, churn intent and bad word of mouth. These are AI chat apps, not games — measured (audit plus 4 preregistered experiments, 3,300 US adults; abstract, preprint) — [De Freitas et al., 2025](https://arxiv.org/abs/2508.19258v3)
- Children reportedly reacted to neglected Tamagotchi deaths with grief and self-blame — weak, snippet only — [Vice, n.d.](https://vice.com/en/article/the-tamagotchi-cemetery)

### 8. Failures and reworks

- **Shadow of War (2018):** selling orcs undercut the Nemesis System, whose promise is building relationships with allies and enemies; the market, gold and loot boxes were removed — expert opinion — [PC Gamer, 2018](https://pcgamer.com/middle-earth-shadow-of-war-is-ditching-loot-boxes)
- **Diablo III:** "players started playing the auction house and not the game"; both auction houses were closed (announced 2013, closed March 2014) — expert opinion — [PCGamesN, updated 2015](https://pcgamesn.com/diablo-iii/it-took-20-minutes-for-blizzard-to-decide-to-kill-the-diablo-3-auction-house)
- **Destiny 2:** capping old gear made rewards "feel like they have an expiration date"; Bungie dropped it, saying execution was "off the mark" — expert opinion — [Shacknews, 2021](https://shacknews.com/article/122969/destiny-2-will-no-longer-sunset-gear-with-infusion-caps-going-forward)
- **Guild Wars 2 (2012):** the Ascended tier backlash in section 3 (the tier stayed) — weak — [PC Gamer, 2012](https://www.pcgamer.com/arenanet-guild-wars-2-ascended-backlash)

### Rules of thumb for the skill

These are inferred from the evidence; none was tested as a rule.

1. If players should care about a character, give them a decision that affects it and a need to look after (§1, Lewis, weak; Bopp, snippet). Not for puzzle or pure arcade games with no persistent character.
2. If art is scarce, start with a name, 2–3 readable traits, a visible state and a short event log, and let traits change behaviour (§2). Not for authored narrative games whose appeal is performance and writing.
3. If you simulate something, show it through a line, an icon or a number, or cut it (RimWorld, Darkest Dungeon). Not for hidden-information mechanics such as Massive Chalice's recessive genes.
4. If you offer customisation, keep it cheap and make sure it gets finished (Birk; IKEA). Do not promise longer retention from it. Not for fixed-protagonist stories.
5. If the core is complex, invest in onboarding; if it can be discovered by trying, skip the long tutorial (Andersen 2012; web puzzle-type games).
6. If you add a side goal or collectible, make it feed the main goal, or remove it (Andersen 2011). Sandbox games may differ.
7. If death is permanent, make the cause visible and the player's choice responsible; treat bug and no-counterplay deaths as defects (DayZ, XCOM). Not for children's, cosy or story-first games.
8. If some players will quit over loss, offer an opt-in softer mode that keeps the loop (Casual mode, God Mode). Not for competitive shared-world games where stakes must match.
9. If characters die or retire, carry something forward: an object, a trait, knowledge or a story beat (§4). Not for one-sitting games.
10. If heirs exist, let the player choose among a few with trade-offs and a tie to the predecessor, so the heir is not a stranger (Rogue Legacy, Massive Chalice; the "stranger" risk itself is unevidenced). Not where one hero is the story.
11. If inheritance is strong, mix it with nurture, cap it and keep some randomness, to limit snowballing and optimal breeding (Massive Chalice, Umamusume caps). Not for idle games built on exponential growth.
12. If early runs would feel pointless, give each a persistent gain or new story (Hades, Rogue Legacy). Not for score-attack games where mastery is the progression.
13. If you add power tiers or retire gear, assume invested players will read it as a loss; prefer new options over bigger numbers (Destiny 2, GW2; weak). Less relevant to single-player games with an ending.
14. If money can skip the thing that creates attachment or story, do not sell it (Shadow of War, Diablo III). Cosmetics are a likely exception, not tested here.
15. Never use guilt, neediness or "don't leave me" messages, and do not sell random rewards to children; disclose odds and prices (De Freitas, FTC, Zendle). This has no genre exception.

### Contradictions and gaps

- Permadeath: Solomon says it creates attachment; DayZ players mostly mourned loot, not the character. Stakes and attachment are separate effects (inferred).
- Harsh loss is loved by DayZ respondents and also makes some stop; Fire Emblem broadened access by removing it. The DayZ sample is committed, mostly young men.
- Manipulation raises short-term engagement and also churn intent.
- Wildermyth keeps lineage minor while Crusader Kings and Massive Chalice centre it.
- No study I found measures the effect of a legacy or inheritance system on retention.
- Attachment evidence is mostly enjoyment, self-report and qualitative work; the play-time evidence is thin and second-hand.
- Not covered or thin: Stardew Valley, The Sims, Nintendogs, Fire Emblem character writing, Reigns, Derby Stallion, Football Manager regens, sports careers, ageing and decline, grind, halls of fame.
- Not readable: Bopp 2019 full text (403, bot block), Birk 2016 (403), Birk dissertation (403), CK3 diary (load error), GameSpot XCOM (403).

### Sources opened

Read as PDF: Erb et al. 2021 (pages 1–10); Allison et al. 2015 (all); Norton et al. 2012 (pages 1–3); Zendle & Cairns 2018 (pages 1–2).

Fetched pages (URLs are in the sections above): Burgess & Jones 2020; Birk & Mandryk 2019 (first 100,000 characters); Andersen 2011 and 2012 project pages (abstract figures only); Worldwalker interview; Game Developer on Hades, Massive Chalice, Darkest Dungeon and RimWorld; Teddy Lee interview; Iwata Asks; PCGamesN XCOM and Diablo III; Inverse God Mode; umamusu.wiki; Wikipedia Rogue Legacy and Nuzlocke; Kreminski et al.; FTC; arXiv abstract; PC Gamer Shadow of War (truncated) and GW2; Shacknews Destiny 2. Also opened, little used: [PC Gamer on Darkest Dungeon, 2016](https://www.pcgamer.com/how-darkest-dungeon-got-inspiration-from-band-of-brothers-and-aliens) and [PC Gamer on Destiny 2, 2024](https://www.pcgamer.com/games/fps/remember-all-those-destiny-2-guns-you-deleted-after-they-got-sunset-bungie-admits-you-shouldnt-have-done-that-we-regret-we-have-no-recovery-mechanism) (truncated).

## Part C: money, economy, store rules and law

### 1. Why players pay
- A survey of 519 free-to-play buyers tested 19 purchase reasons. Unobstructed play, social interaction and economical rationale were positively associated with spend — measured, snippet only (the PDF blocked fetching) — [Hamari et al., 2017](https://trepo.tuni.fi/bitstream/10024/118211/2/why_do_players_buy_in_game_content_2017.pdf)
- UK loot box buyers in interviews named social status and group experience, performance, aesthetics, and fear of missing out on limited items or promotions. These overlap with reasons for buying non-random items — measured, small qualitative sample — [Close & Lloyd, 2021](https://www.gambleaware.org/media/inochmdq/gaming_and_gambling_report_final.pdf)
- About 5% of 7,767 loot box buyers (over about £70 a month) produced about half of loot box revenue. Almost a third of them scored as problem gamblers, and higher spend did not track higher earnings — measured, self-reported, pooled surveys, loot boxes only — [same, 2021](https://www.gambleaware.org/media/inochmdq/gaming_and_gambling_report_final.pdf)
- In January 2014 data, 1.5% of players bought anything and 0.15% produced half of IAP revenue — weak (old, vendor), snippet only — [Swrve, cited by MCV](https://www.mcvuk.com/influence-of-whales-over-f2p-mobile-game-revenue-on-the-rise-report/)
- Casino games convert 4.95% of installs to payers within 30 days, and 3.01% buy again — weak (vendor data read through a recap) — [AppsFlyer recap, 2026](https://gamedevreports.substack.com/p/appsflyer-app-monetization-in-2026)
- Games earn later than other apps: day 1 is 23% of casino day-60 IAP revenue, against a 38% all-app average — weak, same recap — [2026](https://gamedevreports.substack.com/p/appsflyer-app-monetization-in-2026)
- Regret: Steamworks warns that artificial progress barriers and value-hiding currencies tend to make buyers regret purchases — official (platform advice), snippet only — [Steamworks, checked 2026-12](https://partner.steamgames.com/doc/features/microtransactions)

### 2. Choosing a model
No source I opened compares the models. The fit column is **inference** throughout.

| Model | Fits | Needs | Fails for a solo developer when |
|---|---|---|---|
| Premium | Finite, crafted games; Steam/PC; premium mobile | Pre-launch audience, strong store page | No discovery; mobile users will not pay up front |
| Free + one unlock | Mobile puzzle, narrative, arcade | A good free slice and one clear paywall | The free part satisfies, or ends before attachment |
| F2P + IAP | Deep progression, long play | Large player volume, analytics, live tuning | Few installs, so few payers |
| Rewarded ads | Mobile casual with repeatable rewards | Volume, a reward players want | Low traffic; rewards replace purchases |
| Interstitials | Very casual mobile | High volume, natural breaks | Short retention, annoyed players |
| Hybrid (ads + IAP + remove-ads) | Mobile casual to midcore | Both systems tuned | Complexity |
| Subscription | Ongoing content | Continual value | Content stops |
| Season/battle pass | Daily-return games | A steady season schedule | One person cannot keep the content rate |
| Cosmetics | Multiplayer or social, visible avatar | Art output, other players to see it | Single-player, small audience |
| DLC/expansion | Premium with a fanbase | Enough owners | Base game sold little |

- Apple: auto-renewing subscriptions must give ongoing value and last at least 7 days; consumables inside subscriptions are allowed — official — [Apple 3.1.2, checked 2026-12](https://developer.apple.com/app-store/review/guidelines/)
- Steam does not support ad models at all: no forced ads and no rewards for watching. Use a paid game, or F2P with microtransactions or DLC — official — [Steamworks, checked 2026-12](https://partner.steamgames.com/doc/marketing/advertising)
- Steam in-game purchases must use its microtransaction API and Steam Wallet — official — [Steamworks, checked 2026-12](https://partner.steamgames.com/doc/features/microtransactions)
- One indie reported about 2.3% conversion on permanent one-time unlocks, about £15 a day, a month after launch — weak (one game, old), snippet only — [GameAnalytics repost](https://www.gameanalytics.com/blog/an-indie-perspective-launching-a-f2p-game)

### 3. Economy basics
- A source gives currency and a sink removes it. Sources far above sinks make the game easy and remove the reason to buy; sinks far above sources feel punishing — expert — [Unity guide, checked 2026-12](https://unity.com/how-to/what-is-in-game-economy-guide-part-1)
- Track earned against spent over time, excluding bought currency. A lasting surplus means no scarcity: add things to spend on or cut earnings — expert (old) — [Android Developers Blog, 2015](https://android-developers.googleblog.com/2015/10/virtual-currency-sources-and-sinks.html?hl=en)
- Track inventories to catch hoarding, runaway growth and shortages, and keep items useful across progression — expert — [Unity guide, checked 2026-12](https://unity.com/how-to/what-is-in-game-economy-guide-part-1)
- Soft currency is earned in play; hard (premium) currency is mainly bought. Start with one soft currency and, only if needed, one hard one — inference
- Before launch, a spreadsheet of earn and spend per session for days 1, 7 and 30 is enough, then tune from live data — inference (I found no sourced guidance on how much to simulate)
- Purchased currency may not expire, and restorable purchases need a restore mechanism — official — [Apple 3.1.1, checked 2026-12](https://developer.apple.com/app-store/review/guidelines/)
- Google: virtual currency may be used only in the game it was bought for — official — [Play payments, checked 2026-12](https://support.google.com/googleplay/android-developer/answer/9858738)
- Valve: "Use your in-game economy to improve your product and make customers happier" — official (advice) — [Steamworks, checked 2026-12](https://partner.steamgames.com/doc/features/microtransactions)
- Pricing: I found no solid beginner evidence. Use store price tiers, few products, and show the real-money value (see section 7) — inference

### 4. Ads
- Across 21 F2P mobile games and 99,620 users (2016 installs), first-session ad density had no significant effect on time to second session, total playtime or session count. It is observational, most users saw no first-session ad, and no game exceeded one ad a minute — measured — [Burns, Roseboom & Ross, 2016](https://cdn.aaai.org/ojs/12906/12906-52-16423-1-2-20201228.pdf)
- A randomized experiment found rewarded ads cut speedup-card purchases by 36.7%, with no significant effect on total IAP or retention — measured, snippet only (HTTP 403), venue unconfirmed — [Cai et al., SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7481618)
- Another experiment found an average negative effect of rewarded ads on engagement, an inverted-U with frequency, and better results where players needed the reward — measured, snippet only — [Kim, Chen & Ram, SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4230559)
- Vendor claims that ad watchers retain or buy more are correlational: engaged players watch more — weak, snippet only — [GameAnalytics on SOOMLA](https://gameanalytics.com/?p=5278)
- Google bans unexpected full-screen interstitials, including at the start of a level or content segment, and ones not closable after 15 seconds. Opted-in rewarded ads are exempt — official — [Play ads policy, checked 2026-12](https://support.google.com/googleplay/android-developer/answer/9857753)
- Apple: interrupting ads must be marked as ads, have clear close/skip buttons and not trick taps; ad apps need an ad-report option. Apps designed mainly to show ads are not allowed — official — [Apple 2.5.18, 3.2.2, checked 2026-12](https://developer.apple.com/app-store/review/guidelines/)
- First-session load: start with no interstitials — inference

### 5. Benchmarks
- Sample: 11,600 mobile games on GameAnalytics, calendar 2024 (vendor, but has a method page) — measured — [GameAnalytics, 2025](https://investgame.net/wp-content/uploads/2025/02/2025-GameAnalytics-Mobile-Gaming-Benchmarks.pdf)
- D1: top quarter about 26.5–27.7%, bottom quarter 10–11.5%. D7: median 3.4–3.9%, top quarter 7–8%. D28: 75% of games do not exceed 3% — measured — same
- Median D28 by genre (monthly range): card about 2.9–3.2%, casual 0.65–0.75%, role playing 0.39–0.47% — measured — same
- Median sessions about 4 a day, session length 5–6 minutes, daily playtime about 22 minutes — measured — same
- That report has **no payer conversion, ARPDAU or rewarded-ad figures**.
- Day-90 IAP revenue per paying user: casino $11.40, midcore $9.80, casual $7.26 — weak (vendor, recap) — [AppsFlyer recap, 2026](https://gamedevreports.substack.com/p/appsflyer-app-monetization-in-2026)
- Payer conversion and ARPDAU tables on blogs disagree widely (RPG conversion "about 1.5%" in one, "4–8%" in another) and give no method. The skill should not state a target — weak, snippet only — [example](https://maf.ad/en/blog/mobile-game-conversion-rates/)

### 6. Store rules
**Apple** — all official, [guidelines, checked 2026-12](https://developer.apple.com/app-store/review/guidelines/)
- 3.1.1: unlocks, currencies and levels use in-app purchase. Random-item purchases must disclose odds per item type before purchase.
- 1.3 Kids Category: no outbound links or purchasing unless behind a parental gate; no third-party analytics or ads, with limited exceptions.
- 5.1.4: comply with COPPA, GDPR and similar; apps primarily for kids should not include third-party ads or analytics.
- US storefront: external purchase links and calls to action need no entitlement.

**Google Play** — all official, checked 2026-12
- Play billing is required for paid downloads and in-app purchases except under listed alternative or external-link programs. Odds must be disclosed before buying random items — [payments](https://support.google.com/googleplay/android-developer/answer/9858738)
- Child audiences: self-certified ad SDKs only, no interest-based ads, no interstitial at app launch, opt-in ads that interrupt must be closable after 5 seconds, and virtual coins must be distinct from real money — [Families](https://support.google.com/googleplay/android-developer/answer/9893335?hl=en)

**External payments, 2026**
- US, Apple: in December 2025 the Ninth Circuit held Apple may charge a cost-based commission on link-outs and sent the rate back to the district court — expert (law firm) — [Fenwick, 2025](https://www.fenwick.com/insights/publications/ninth-circuit-largely-upholds-ruling-in-epic-v-apple). The Supreme Court case was still being briefed on 2026-12-14 — official (party brief) — [Apple reply brief](https://www.supremecourt.gov/DocketPDF/25/25-1311/437546/20261214150942126_2026-12-14%20No.%2025-1311%20Apple%20Merits%20Reply%20Brief.pdf). I could not confirm the rate charged today.
- US, Google: enrolled developers report and pay fees from 2026-10-01; external content link developers have until 2027-02-01 to report downloads and pay. The page gives no rates — official — [Play help](https://support.google.com/googleplay/android-developer/answer/15582165?hl=en)
- EU, Apple, from 2026-10-01: In-App Purchase 26% (15% for most developers), alternative processing 20% (10%), link-out 15% (10%), off-App Store 5%. No web-purchase links for under-13s; a parental gate for under-18s — official — [Apple Newsroom, 2026](https://www.apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union/)

### 7. Law and enforcement (not legal advice)
- EU CPC key principles (March 2025): clear pricing and pre-contract information, no hiding costs or pressuring currency purchases, respect withdrawal rights and children's vulnerability — official — [Commission, 2025](https://commission.europa.eu/news-and-media/news/european-commission-hosts-stakeholders-talks-application-cpc-networks-key-principles-games-virtual-2025-06-03_en)
- EU Digital Fairness Act, **proposal only** (2026-11-11): real-money value shown for currency items; loot box odds and an easy off switch; paid currency off by default and random rewards disabled for children; no pay-to-win or pay-to-progress aimed at children — expert — [Pinsent Masons, 2026](https://www.pinsentmasons.com/out-law/analysis/digital-fairness-act-proposal-puts-video-game-monetisation-models-in-focus)
- The same article reports a CPC coordinated action covering games such as Candy Crush Saga, Minecraft and Clash of Clans, with no breaches established yet — expert, 2026 — same link
- Epic/Fortnite: $245M refunds for confusing one-press purchases, child charges without parental consent and locking disputing accounts; a separate $275M COPPA penalty — official — [FTC, 2023](https://www.ftc.gov/node/80648)
- HoYoverse/Genshin: $20M, no loot box sales to under-16s without parental consent, odds disclosure, and a direct real-money option when loot boxes are sold for virtual currency. Terms were proposed, pending court approval (approval not checked) — official — [FTC, 2025](https://ftc.gov/business-guidance/blog/2025/01/level-tips-businesses-ftcs-settlement-genshin-impact-developer-hoyoverse)
- COPPA amendments: compliance date 2026-04-22; parental consent needed before disclosing children's data to third parties — official, snippet only — [Federal Register, 2025](https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule)
- UK (2026-12-04): a government-commissioned study found odds disclosure not universal, spend controls rarely met and refund terms often unclear; 45.2% of surveyed children (convenience sample) spent on random rewards or related currency in a year — measured — [DCMS, 2026](https://www.gov.uk/government/publications/understanding-player-experiences-of-loot-box-protections/understanding-player-experiences-of-loot-box-protections-report)
- UK: advertising regulators require loot box disclosure in ads and store listings (notice window ended 2026-05-26) — official, snippet only — [Lewis Silkin, 2026](https://www.lewissilkin.com/insights/2026/02/27/new-tough-measures-brought-in-by-the-asa-on-advertising-loot-boxes-in-the-uk-102mknq)
- PEGI now rates paid random items at 16 (reported from June 2026) — weak, snippet only — [Osborne Clarke, 2026](https://www.osborneclarke.com/insights/games-loot-boxes-get-16-plus-age-rating-europe-under-pegi-overhaul)
- Brazil: Law 15.211/2025 bans paid loot boxes in games aimed at or likely accessed by minors, in force 2026-03-17 — weak, snippet only — [PC Gamer](https://www.pcgamer.com/gaming-industry/brazils-president-has-signed-a-ban-on-selling-loot-boxes-to-minors-as-part-of-a-larger-online-child-safety-law)
- Belgium treats paid loot boxes as gambling (2018). A Dutch top administrative court overturned the FIFA loot box penalty (that case only) — weak, snippet only — [PC Gamer](https://www.pcgamer.com/belgiums-gambling-commission-rules-against-loot-boxes-in-overwatch-fifa-18-and-csgo/), [CMS](https://cms.law/en/nld/legal-updates/Dutch-court-rules-fifa-loot-boxes-not-a-game-of-chance-revokes-ea-penalty)
- Turkey: a law in the Official Gazette of 2026-05-01 (no. 33240) requires foreign game platforms over 100,000 daily accesses to name a local representative; no loot box ban found — weak, snippet only, Gazette text not read — [CMS](https://cms.law/en/tur/legal-updates/tuerkiye-s-amends-internet-law-with-new-framework-for-digital-game-platforms-and-enhanced-obligations-for-social-network-providers)

### 8. Harm and dark patterns
- Loot box engagement is associated with problem gambling across about a dozen studies, with moderate effects; direction of cause is not established — measured (review by the authors) — [Close & Lloyd, 2021](https://www.gambleaware.org/media/inochmdq/gaming_and_gambling_report_final.pdf)
- Survey of 7,422 gamers: the link was far stronger for loot boxes (η²=0.054) than for other purchases (η²=0.004) — measured, snippet only — [Zendle & Cairns, 2018](https://eprints.whiterose.ac.uk/139116/1/journal.pone.0206767.pdf)
- Named nudges: free boxes that cost money to open, price anchoring, limited-time offers, costs hidden behind currency — expert — [Close & Lloyd, 2021](https://www.gambleaware.org/media/inochmdq/gaming_and_gambling_report_final.pdf)
- 1,104 players reported 35 unfair or misleading techniques in eight domains — measured, snippet only — [Petrovskaya & Zendle](https://link.springer.com/article/10.1007/s10551-021-04970-6)
- Guilt prompts: I found no source. Treat "do not guilt the player" as a design choice — inference

### 9. Failures and fair models
- **Battlefront II (2017):** EA switched off all purchases hours before launch after backlash over unfair advantage, and apologised — measured event — [TechCrunch, 2017](https://techcrunch.com/2017/11/16/hours-before-launch-ea-strips-micro-transactions-from-star-wars-battlefront-ii/)
- **Shadow of War (2018):** buying orcs weakened the core Nemesis system, and the market, gold and loot boxes were removed — measured event — [PC Gamer, 2018](https://pcgamer.com/middle-earth-shadow-of-war-is-ditching-loot-boxes)
- **Fortnite and Genshin:** design and disclosure failures with money penalties (section 7) — official
- **Diablo Immortal (2022):** record-low Metacritic user scores over monetization, yet it still earned millions early. User scores are unverified reviews — weak, snippet only — [VGC](https://www.videogameschronicle.com/news/diablo-immortal-now-has-the-lowest-user-score-in-metacritic-history)
- **Fair, Path of Exile:** cosmetic-only purchases, grown from supporter packs after a $10 early-access campaign raised over $2.5M; the studio declined very high packs when buyers seemed to overspend — expert (developer interview, old) — [Game Developer, 2014](https://gamedeveloper.com/business/the-mechanics-and-ethics-of-free-to-play-in-i-path-of-exile-i-)
- **Fair, Deep Rock Galactic:** paid game plus cosmetic packs; 4M sales by June 2022; a disliked pack was reworked — weak, snippet only; sales do not prove the model caused them — [PC Gamer](https://pcgamer.com/deep-rock-galactic-studio-remakes-cosmetic-dlc-after-fans-complain-everyone-gets-the-original-designs-for-free)

### Rules of thumb for the skill
1. If the game has an end and little replay, then default to premium or free plus one unlock (inference, §2).
2. If one person cannot ship content on a fixed schedule, then skip battle passes and subscriptions (inference; Apple 3.1.2, §2).
3. If expected installs are small, then do not rely on ads or F2P IAP, because few players pay (§1, §2).
4. If the target is Steam, then plan no ads, including rewarded ones (§2).
5. If selling power would undercut the core fun, then sell something else (§9, Shadow of War, Battlefront II).
6. If other players can see the character, then test cosmetics first (§1, §9).
7. If adding currency, then list every source and sink, and track earned against spent (§3).
8. If selling currency, then show the real-money value, never expire it, and do not force leftover balances (§3, §7).
9. If selling anything random, then first consider selling it directly; otherwise disclose odds, check age and country rules, and expect a 16 rating in PEGI markets (§6, §7).
10. If using interstitials, then place them only at natural ends, never at launch or level start (§4).
11. If offering rewarded ads, then make them opt-in and compare IAP revenue with and without them (§4).
12. If children are plausible players, then drop loot boxes and behavioural ads and add an age screen and parental gate (§6, §7).
13. If using a countdown or "limited" label, then make it true; never add one-tap purchases without confirmation (§7 FTC, §8).
14. If comparing to benchmarks, then use the same genre and a source with a method, and never state a payer target from blogs (§5).
15. If linking to outside payment, then re-check the store page that day (§6).

### Contradictions and gaps
- Ads and retention: the 2016 observational study finds no effect, while experiment snippets show effects that depend on user and frequency. Neither covers heavy interstitial load well.
- Payer and ARPDAU numbers: no primary, current, by-genre source was found.
- Apple US link commission: snippets conflict (one says 0% now).
- Google US fee rates: the official page I opened gives none; snippets say 10%/20% and disagree on the Epic settlement status.
- PEGI threshold and start date, Brazil, Belgium, Netherlands, Turkey and COPPA rest on snippets: verify before publishing.
- Not researched: Artifact, Google's EU terms, Germany/China/Korea/Japan rules, UK CMA enforcement.
- Thin: first purchase timing, regret, pricing, pre-launch simulation, season pass and subscription results for small developers, guilt tactics.

### Sources opened
1. https://developer.apple.com/app-store/review/guidelines/ (first 100,000 of 114,387 characters)
2. https://support.google.com/googleplay/android-developer/answer/9858738
3. https://support.google.com/googleplay/android-developer/answer/9857753
4. https://support.google.com/googleplay/android-developer/answer/9893335?hl=en
5. https://support.google.com/googleplay/android-developer/answer/15582165?hl=en
6. https://www.apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union/
7. https://partner.steamgames.com/doc/features/microtransactions
8. https://partner.steamgames.com/doc/marketing/advertising
9. https://commission.europa.eu/news-and-media/news/european-commission-hosts-stakeholders-talks-application-cpc-networks-key-principles-games-virtual-2025-06-03_en
10. https://www.pinsentmasons.com/out-law/analysis/digital-fairness-act-proposal-puts-video-game-monetisation-models-in-focus
11. https://www.ftc.gov/node/80648
12. https://ftc.gov/business-guidance/blog/2025/01/level-tips-businesses-ftcs-settlement-genshin-impact-developer-hoyoverse
13. The DCMS report (§7; first 100,000 of 249,082 characters)
14. The GambleAware report (§1; executive summary pages)
15. The GameAnalytics 2025 PDF (§5; pages 1–20)
16. The Burns et al. paper (§4; all)
17. The Apple Supreme Court reply brief (§6; introduction pages)
18. https://www.fenwick.com/insights/publications/ninth-circuit-largely-upholds-ruling-in-epic-v-apple
19. https://unity.com/how-to/what-is-in-game-economy-guide-part-1
20. https://android-developers.googleblog.com/2015/10/virtual-currency-sources-and-sinks.html?hl=en
21. https://gamedevreports.substack.com/p/appsflyer-app-monetization-in-2026
22. https://gamedevreports.substack.com/p/gameanalytics-mobile-and-pc-game (2026 sample: 16,262 mobile games; no monetization figures)
23. The TechCrunch, PC Gamer and Game Developer articles in §9
