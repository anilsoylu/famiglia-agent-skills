#!/usr/bin/env python3
"""Check finished posts against platform limits and this skill's rules before anyone is asked to approve them.

  python3 check_post.py posts/*/post.json

Exit 1 on any ERROR. WARN lines need a look, not always a fix. Needs ffprobe. post.json fields are described in the
skill's references/formats.md. Working margins are ours: the platforms don't publish exact ones for organic posts.
"""
import json, re, subprocess, sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

LIMITS = {  # checked Dec 2026 against the TikTok Content Posting API and Instagram Platform docs
    "tiktok": {"slides": (2, 35), "title": 90, "caption": {"slides": 4000, "video": 2200}},
    "instagram": {"slides": (2, 20), "title": None, "caption": {"slides": 2200, "video": 2200}},
}
MARGINS = {  # left, right, top, bottom as a share of the frame
    ("tiktok", "slides"): (.06, .12, .10, .20), ("tiktok", "video"): (.06, .12, .10, .20),
    ("instagram", "slides"): (.06, .06, .06, .08), ("instagram", "video"): (.06, .12, .10, .20),
}
MIN_FONT = 40  # px on a 1080 px wide frame
STORE = re.compile(r"\b(app store|google play|play store|download (it|now|the app)|link in bio|hemen indir)\b", re.I)
PRICE = re.compile(r"[$€£₺]\s?\d|\d\s?(?:TL|USD|EUR)\b")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    if r.returncode:
        return None
    d = json.loads(r.stdout)
    streams = d.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), {})
    return {"codec": video.get("codec_name"), "w": video.get("width", 0), "h": video.get("height", 0),
            "audio": any(s["codec_type"] == "audio" for s in streams), "seconds": float(d.get("format", {}).get("duration") or 0)}


def check_text(slides, size, post, err, warn):
    w, h = size
    left, right, top, bottom = MARGINS[(post["platform"], post["kind"])]
    app = re.compile(r"(?<!\w)" + re.escape(post["app"]) + r"(?!\w)", re.I)
    named = []
    for n, s in enumerate(slides, 1):
        boxes = s.get("texts", [])
        for b in boxes:
            short = b["text"].replace("\n", " ")[:40]
            if b["x"] < left * w - 1 or b["x"] + b["w"] > (1 - right) * w + 1 or b["y"] < top * h - 1 or b["y"] + b["h"] > (1 - bottom) * h + 1:
                err(f"slide {n}: '{short}' leaves the safe area; the app's buttons or caption can cover it")
            if b["font"] * 1080 / w < MIN_FONT:
                err(f"slide {n}: '{short}' is {b['font'] * 1080 / w:.0f} px; use at least {MIN_FONT}")
            named += [n] * len(app.findall(b["text"]))
            if STORE.search(b["text"]):
                err(f"slide {n}: '{short}' is a store call to action; let the app appear as something the person uses")
            if PRICE.search(b["text"]):
                warn(f"slide {n}: '{short}' has a price; the app's own price stays off the slides")
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                across = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
                down = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
                # boxes of tightly set lines touch without the letters touching
                if across > 0 and down > .3 * min(a["font"], b["font"]):
                    err(f"slide {n}: '{a['text'][:25]}' and '{b['text'][:25]}' overlap")
    if len(named) > 1:
        err(f"the app is named {len(named)} times (slides {', '.join(map(str, named))}); name it once")
    if named and named[0] == 1:
        err("the app is named on slide 1; open with the viewer's problem")
    if not named:
        warn("the app is never named on a slide; fine for a reach post, not for one meant to bring downloads")
    return any(re.search(r"\d", b["text"]) for s in slides for b in s.get("texts", []))


def check_post(path):
    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    base = Path(path).resolve().parent
    post = json.loads(Path(path).read_text())
    missing = [k for k in ("app", "platform", "kind", "files", "caption", "ai_generated", "account") if k not in post]
    if missing:
        return post, [f"post.json lacks: {', '.join(missing)}"], []
    platform, kind = post["platform"], post["kind"]
    if platform not in LIMITS or kind not in ("slides", "video"):
        return post, [f"unknown platform/kind: {platform}/{kind}"], []
    lim, files = LIMITS[platform], [base / f for f in post["files"]]
    if not isinstance(post["ai_generated"], bool):
        err("ai_generated must be true or false; it decides the platform's AI label")
    if lim["title"] and len(post.get("title", "")) > lim["title"]:
        err(f"title is {len(post['title'])} characters; {platform} allows {lim['title']}")
    if len(post["caption"]) > lim["caption"][kind]:
        err(f"caption is {len(post['caption'])} characters; {platform} {kind} allow {lim['caption'][kind]}")
    info = []
    for f in files:
        p = probe(f) if f.is_file() else None
        if not p:
            err(f"{f.name}: missing or unreadable")
        else:
            info.append((f, p))
    if kind == "slides":
        lo, hi = lim["slides"]
        if not lo <= len(files) <= hi:
            err(f"{len(files)} slides; {platform} takes {lo} to {hi}")
        if len({(p["w"], p["h"]) for _, p in info}) > 1:
            err("slides differ in size; Instagram crops every slide to the first one")
        for f, p in info:
            ratio = p["w"] / p["h"] if p["h"] else 0
            if p["codec"] != "mjpeg":
                err(f"{f.name}: {p['codec']}, must be JPEG")
            if f.stat().st_size > 8e6:
                err(f"{f.name}: over 8 MB")
            if platform == "instagram" and not .8 - 1e-3 <= ratio <= 1.91 + 1e-3:
                err(f"{f.name}: {p['w']}x{p['h']}; an Instagram carousel needs 4:5 to 1.91:1, render it with --size 1080x1350")
            if platform == "tiktok" and abs(ratio - 9 / 16) > .01:
                warn(f"{f.name}: {p['w']}x{p['h']} is not 9:16; TikTok shows bars around it")
        screens = sorted(post.get("app_screens", []))
        if len(screens) > 3:
            err(f"{len(screens)} app screens; use 2 or 3")
        if any(b - a == 1 for a, b in zip(screens, screens[1:])):
            err("two app screens in a row; put a slide of the story between them")
        if screens and screens[0] == 1:
            err("slide 1 is an app screen; open with the viewer's problem")
    else:
        if len(files) != 1:
            err("a video post has exactly one file")
        for f, p in info:
            if abs(p["w"] / max(p["h"], 1) - 9 / 16) > .01:
                err(f"{f.name}: {p['w']}x{p['h']}, must be 9:16")
            if p["codec"] != "h264":
                err(f"{f.name}: {p['codec']}, must be h264")
            if p["seconds"] < 3:
                err(f"{f.name}: {p['seconds']:.1f} s; the minimum is 3")
            if not p["audio"]:
                warn(f"{f.name}: no sound; add it or pick a sound in the app")
    if post.get("slides_json"):
        s = json.loads((base / post["slides_json"]).read_text())
        if check_text(s["slides"], s["size"], post, err, warn) and not (post.get("claims") and (base / post["claims"]).is_file()):
            warn("a slide shows a number but there is no claims file; list where each number comes from")
    elif kind == "slides":
        warn("no slides_json, so text size, margins and app mentions were not checked; look at every slide")
    return post, errors, warnings


def check_schedule(posts):
    """Per account: at least 3 hours apart, at most 3 a day."""
    out, by = [], defaultdict(list)
    for name, p in posts:
        if p.get("when"):
            t = datetime.fromisoformat(p["when"].replace("Z", "+00:00"))
            if t.tzinfo is None:
                out.append(f"{name}: 'when' has no time zone, e.g. 2027-01-05T18:00:00+03:00")
                continue
            by[(p.get("platform"), p.get("account"))].append((t, name))
    for (platform, account), rows in by.items():
        rows.sort()
        for (a, an), (b, bn) in zip(rows, rows[1:]):
            if b - a < timedelta(hours=3):
                out.append(f"{platform} {account}: {an} and {bn} are less than 3 hours apart")
        for i in range(len(rows) - 3):
            if rows[i + 3][0] - rows[i][0] < timedelta(hours=24):
                out.append(f"{platform} {account}: more than 3 posts in 24 hours from {rows[i][1]}")
                break
    return out


def main(paths):
    if not paths:
        sys.exit(__doc__)
    bad, posts = 0, []
    for p in paths:
        post, errors, warnings = check_post(p)
        posts.append((p, post))
        print(f"{'FAIL' if errors else 'ok  '} {p}")
        for e in errors:
            print(f"     ERROR {e}")
        for w in warnings:
            print(f"     WARN  {w}")
        bad += len(errors)
    for e in check_schedule(posts):
        print(f"ERROR schedule: {e}")
        bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
