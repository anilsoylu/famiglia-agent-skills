---
name: app-shorts
description: Make TikTok and Instagram slideshows and short vertical videos that market an app, from researching formats that already work to rendering, scheduling through Postiz and ranking posts by downloads. Use for a carousel, slideshow, Reel, TikTok, UGC script or organic posting plan for an app. Not for App Store screenshots (bold-store-screenshots) or written content plans (content-strategy).
---

# App shorts

Posts that people watch for their own sake, in which the app turns up as something a person really uses. The format earns
the views; where and how the app appears earns the downloads. Treat them as two jobs and measure the second.

Scripts are in this skill's `scripts/` folder. Work in a folder of the user's project, for example `shorts/`, never in
the skill's folder. Copy the task's language: posts are written in the audience's language, not in this file's.

## Rules that hold in every post

- **The post is about the viewer's problem.** The app comes late, is named once, and shows 2 or 3 real screens that are
  never back to back. No store card, no "download it", no app price. If the user asks for one anyway, make it their way
  and say in one line that it tends to cost views and downloads.
- **Take the structure, never the material.** Keep a reference's hook type, pacing and story shape. Write new words and
  make new pictures. Never reuse someone's images, footage or face.
- **Nothing invented.** No made-up testimonial, result, view count or download number. An AI persona can show a routine
  or a tip; it can't claim "I lost 8 kg with this". If asked for one, say why not and offer a true angle: a real review
  with permission, the user's own story, or the problem itself.
- **Label AI.** Set `ai_generated` in `post.json` for any generated person, place or voice, and for a staged scene that
  looks like real footage. Never present staged footage as a real event.
- **Text is drawn by code, never by an image model.** It stays spelled right, editable and inside the safe area.

## Workflow

### 1. Learn the app

Read the repo, the store page and earlier posts first. Then ask only for what is missing: what the app does in one line,
who it is for, which 2 or 3 accounts to start with, and real app screens. Ask which image source to use if the
idea needs generated pictures: Gemini, OpenAI, OpenRouter, fal, the agent's own image tool, or the user's photos.
`references/images-and-clips.md` has the details.

Also ask where these customers already talk to each other. If there is a group, a school, a community or an affiliate
network, say so: that is often a cheaper first channel than posting, and it tells you which words they use.

### 2. Build the reference library

Give the user 12 TikTok searches in the audience's words (problems and situations, not the app's category). The user
sorts by likes and sends 60 to 80 posts as links or screenshots; use a browser or scraper only if one is already set up.
For each post note: the hook word for word, what makes people go on to the next slide or second, how it ends, where a
product appears, and how hard it is to adapt.

Rank by what the format did, not by who posted it:

- outlier score = views ÷ the median views of that account's 20 posts before it. 5 or more is worth studying;
- the same format working on 3 or more unrelated accounts beats one huge post;
- save rate (saves ÷ views) shows usefulness. Many views with a like rate under 1% suggests paid reach.

Mark a number you can't see as unknown. Show the 5 best formats with links, and **stop** for the user's pick.
`references/formats.md` lists formats, sizes and the `post.json` fields.

### 3. Find the idea

Read `references/craft.md` before this step. It is what separates a post people finish from a template.

Sketch three ideas from the app's own world. For each: the one object that travels through the whole post and changes,
the first frame, the last frame, and how the app enters. They must differ in object and medium, not only in colour. Pick
the strongest and say in one line why. If the app's name could be swapped for a competitor's and nothing would break,
the idea is not specific enough.

### 4. Make one, then stop

Build a single post end to end:

1. Write the time plan: beats, holds and exact words. Record each factual claim and its source in `claims.md`.
2. Build the page and check it as rough frames: `node <skill>/scripts/render.mjs strip page.html --out strip.jpg`.
   Composition first, then light and colour, then texture.
3. Render full size and look at every slide, or at the strip and the first, middle and last second of a video.

Show it and **stop**. Write the user's notes into `shorts/notes.md` and apply them to every later post.

### 5. Produce

| Kind | How |
|---|---|
| Slideshow | `scripts/render.mjs slides`, once per platform size: `1080x1920` for TikTok, `1080x1350` for an Instagram carousel |
| Coded film (15–30 s) | `scripts/render.mjs check`, then `scripts/render.mjs video`; one source gives slides and film |
| Screen recording | Hook from `scripts/render.mjs video`, then the recording: `scripts/make_video.py --clip hook.mp4 --clip screen.mov@2-9 --srt subs.srt` |
| UGC | `references/ugc.md`: brief, script and shot list for the person filming; then cut and subtitle their footage with `scripts/make_video.py` |
| AI clip | `scripts/generate_media.py clip`. Without `--live` it only prints the request. State the price and get a yes before each paid batch |

### 6. Check

Write a `post.json` per post and run `python3 <skill>/scripts/check_post.py shorts/*/post.json`. Fix every ERROR. Then look
at the output yourself: the script can't see a dull first frame, a wrong app screen or a picture that contradicts its
line.

### 7. Get approval, then schedule

Show one table: post, account, caption, date and time with time zone, and what the user must do on the phone. **Stop**
until the user approves those rows. Then follow `references/postiz.md`: upload the files, schedule through the Postiz MCP,
read the calendar back and list anything missing or different.

No Postiz? Leave the files, captions and the table in the folder. The user posts by hand and nothing else changes.

Start with 2 or 3 accounts and at most 3 posts a day each, at least 3 hours apart: two variations of what works and one
new format. No winner yet? Test the 5 formats first. More accounts come only after one format brings downloads.

### 8. Rank by downloads

Each week, put views and estimated downloads per post in a CSV and run `scripts/rank_posts.py`. Match download spikes to
the hours a post took off and call the result an estimate. Leave a post you can't match empty; empty is not zero.

- Don't drop a format after one flop. The script calls fewer than 3 posts "too early".
- Views but no downloads: change how the app enters the story, not the hook.
- Downloads per view fine but few views: change the first frame or the hook.
- Installs but no trials: the store page or onboarding leaks, and more posts won't fix it.

Record what was tested and learned in `shorts/experiments.md`, and read it before the next batch.

### 9. Scale the winner

Make 10 to 15 variations of the format with the best downloads per 1,000 views. Keep its structure. Change **one** thing
per post (hook, opening picture, object, wording, or language and market) and write which one in `variable`, or
the next ranking can't tell you why something worked. Spread them over the accounts and go back to step 8.

## If something fails

| Failure | Fix |
|---|---|
| `playwright-core not found` | Run `npm i playwright-core` in the work folder and start `scripts/render.mjs` from there |
| `the page never set window.FILM` | The page threw an error first; it is printed below that line. See the page contract in `references/craft.md` |
| `looks different when shot again` | `render(t)` uses the clock, `Math.random` or a CSS animation. Compute everything from `t` and a seeded generator |
| `blocked network request` | Save the font, image or library next to the page |
| Text outside the safe area | Move or shorten it. Don't shrink it under 40 px |
| Instagram refuses the carousel | It takes JPEG between 4:5 and 1.91:1. Render again with `--size 1080x1350`; don't crop the TikTok slides |
| A generated face looks artificial or drifts | Edit the first reference again, never an edited picture (`references/images-and-clips.md`) |
| `no image in the reply` | The provider refused the prompt. Change the prompt; don't resend the same one |
| Postiz says published, TikTok shows nothing | Inbox mode: the post waits in the TikTok app for up to 24 hours. Report it as "in the inbox" |
| The user rejects the post as template-like | Go back to step 3 with a different object and medium, not a new colour |
