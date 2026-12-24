#!/usr/bin/env python3
"""Rank post formats by estimated downloads per 1,000 views, not by views.

  python3 rank_posts.py posts.csv

CSV columns: post, format, views, downloads. Optional: saves. `downloads` is your estimate for that post (match the
hours it took off with the spikes in App Store Connect or Play Console). Leave it empty when you can't tell: empty means
unknown and is never counted as zero.
"""
import csv, sys
from collections import defaultdict

MIN_POSTS, MIN_DOWNLOADS = 3, 10


def number(v):
    v = (v or "").strip().replace(",", "").replace("_", "").lstrip("~")
    return float(v) if v else None


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    lacking = {"post", "format", "views", "downloads"} - set(rows[0] if rows else [])
    if lacking:
        sys.exit(f"{path}: no rows, or missing columns: {', '.join(sorted(lacking))}")
    out = []
    for n, r in enumerate(rows, 2):
        try:
            views, downloads, saves = number(r["views"]), number(r["downloads"]), number(r.get("saves"))
        except ValueError as e:
            sys.exit(f"{path} line {n}: {e}")
        if not views:
            sys.exit(f"{path} line {n}: views is empty or 0")
        out.append({"post": r["post"], "format": r["format"].strip(), "views": views, "downloads": downloads, "saves": saves})
    return out


def rank(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["format"]].append(r)
    out = []
    for name, rs in groups.items():
        known = [r for r in rs if r["downloads"] is not None]
        saved = [r for r in rs if r["saves"] is not None]
        views, downloads = sum(r["views"] for r in known), sum(r["downloads"] for r in known)
        if not known:
            verdict = "unknown: no download estimate"
        elif len(known) < MIN_POSTS:
            verdict = f"too early: {len(known)} of {MIN_POSTS} posts"
        elif downloads < MIN_DOWNLOADS:
            verdict = f"weak evidence: {downloads:.0f} downloads in total"
        else:
            verdict = "enough to compare"
        out.append({"format": name, "posts": len(rs), "views": sum(r["views"] for r in rs), "downloads": downloads if known else None,
                    "per_1k": 1000 * downloads / views if known else None,
                    "save_rate": sum(r["saves"] for r in saved) / sum(r["views"] for r in saved) if saved else None, "verdict": verdict})
    return sorted(out, key=lambda g: (g["per_1k"] is None, -(g["per_1k"] or 0)))


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    show = lambda v, f: "?" if v is None else f.format(v)
    print("| format | posts | views | est. downloads | est. downloads / 1k views | save rate | verdict |\n|---|---|---|---|---|---|---|")
    for g in rank(load(argv[0])):
        print(f"| {g['format']} | {g['posts']} | {g['views']:,.0f} | {show(g['downloads'], '{:,.0f}')} | {show(g['per_1k'], '{:.2f}')} "
              f"| {show(g['save_rate'], '{:.1%}')} | {g['verdict']} |")
    print("\nDownloads per post are estimates: neither TikTok nor the stores link a download to an organic post.")


if __name__ == "__main__":
    main(sys.argv[1:])
