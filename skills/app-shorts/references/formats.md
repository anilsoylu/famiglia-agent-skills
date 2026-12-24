# Formats, sizes and post.json

## Slideshow formats

| Format | Works because | App enters |
|---|---|---|
| Story: problem → worse → turn → result | People swipe to learn how it ends; it built the most intent in our sources | In the turn, as something the person uses |
| Mistakes or rules list ("5 things I stopped doing") | Useful enough to save | As one item, or on the last slide |
| Help me choose (same place, 5–6 numbered options) | People comment a number | As the tool that made the options |
| App roundup ("apps that run my week") | Saved for later | As one of 4 or 5 honest picks; say it is yours |
| Step by step | Ends with something done | As one step |
| Quiz or test yourself | The viewer waits for their result | On the result slide |

## Video formats

| Format | Needs |
|---|---|
| Coded film | A page (`references/craft.md`); no camera, no paid service |
| Hook + screen recording | A 2–3 s hook, then the app doing one thing from start to finish |
| Founder talking | The user, a phone and one true story about why the app exists. Free, and hard to copy |
| POV, reaction, before and after without speech | A person filming; easy to repeat in other languages |
| Voiceover demo or comparison | A script (`references/ugc.md`) |

## Hooks

Name a specific situation, not a category. "Tips to save money" is a category; "Payday was Friday. It's Tuesday." is a
situation. Types to rotate: a confession, a number that needs explaining, a mistake, a question with a surprising answer,
a before and after, something odd in the picture. The picture and the line must not say the same thing twice.

## Sizes and limits

Checked in December 2026 in the TikTok Content Posting API and Instagram Platform docs. `scripts/check_post.py` enforces them.

| | TikTok slides | TikTok video, Reel | Instagram carousel |
|---|---|---|---|
| Size | 1080x1920 | 1080x1920 | 1080x1350 (allowed: 4:5 to 1.91:1) |
| Count or length | up to 35 | 15–30 s is our default | 2–20, all cropped to the first one's shape |
| File | JPEG | MP4, H.264 | JPEG, up to 8 MB |
| Caption | title 90, text 4,000 | 2,200 | 2,200 |

Safe area, our working margins: left 6%, right 12%, top 10%, bottom 20% on 9:16; 6% and bottom 8% on a carousel. Buttons
and the caption cover the rest.

## post.json

One per post, next to its files:

```json
{
  "app": "Example", "platform": "tiktok", "kind": "slides", "account": "@example",
  "files": ["tt/01.jpg", "tt/02.jpg"], "slides_json": "tt/slides.json",
  "title": "", "caption": "", "when": "2027-01-05T18:00:00+03:00",
  "app_screens": [4, 6], "ai_generated": true, "claims": "claims.md",
  "format": "story", "variable": "hook"
}
```

`platform` is `tiktok` or `instagram`; `kind` is `slides` or `video`. `app_screens` lists the slides that show the app,
counted from 1. `slides_json` is the file `scripts/render.mjs slides` writes; without it, text isn't checked.
