# UGC: brief, script, money and edit

UGC here means a real person films for the app: the user, a customer or a paid creator. It costs money or time, so prove
the message with slideshows or the user's own videos first.

## Can it pay?

Fill this in with the user's numbers before anyone films. Mark assumptions as assumptions.

- CAC = all campaign costs ÷ new paying customers. Costs include creator fees, bonuses, editing and tools.
- Target CAC = gross profit per customer over their lifetime ÷ (1 + target ROI).
- Highest payable CPM = target CAC × (paying customers ÷ views) × 1,000.
- Decide in advance: the hypothesis, the one thing being varied, the budget, the number of videos, the end date, and the
  results that mean "scale" and "stop".

Ten videos from one creator in one format say little about the channel. When it fails, find the step that broke (views,
installs, trials, payment) before blaming the format.

## Finding people

Existing users first, then small creators whose audience is the customer. Judge the last 10 to 20 videos, not the
follower count: steady views, comments from the right people, and a natural place for the app. Ask what they would film
first. Start with a small paid trial. Several small tests teach more than one expensive one. Give each person a link or
code.

A paid creator has to disclose it: use the platform's paid partnership or branded content label. Agree in writing on usage
rights (organic, ads, how long) before reusing the video.

## Script template

```
Audience / situation:
What is being tested:            (one variable)
Format and reference link:       (structure only)
0–2 s   picture:                 on-screen text:            first words:
Beat 1  the problem, one concrete moment
Beat 2  what they tried, why it failed
Beat 3  the app in use: which screen, which action
Beat 4  what changed, only if it is true for this person
Last line:                       (no "download now")
Must be true:                    (features and results we can back up)
Never say:
```

Write 2 hooks per script and keep the body the same, so the hook is what gets tested. Give the creator the points and
let them use their own words; a read-out script sounds like an ad. Don't write a personal result for someone to recite.

## Shot list and edit

- Ask for vertical video, the phone's main camera, window light, a quiet room, each beat filmed twice, and 3 seconds of
  silence. Get the app's screen recording separately, with notifications off and no real user data in it.
- Cut at pauses. Transcribe with Whisper if it is installed, then listen to or re-transcribe each join: its word times
  can be up to a second early.
- Change something every 1 to 3 seconds: a cut, a closer crop or a screen.
- Subtitles follow what is said in the final cut. Proofread names, numbers and the app's name.
- Never retouch or regenerate the person's face, body or voice.
- `scripts/make_video.py --clip a.mp4@0-3.2 --clip b.mp4@1-6 --srt subs.srt --out post.mp4` joins, subtitles and levels it.
