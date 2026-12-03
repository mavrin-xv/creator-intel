#!/usr/bin/env python3
"""Profile snapshot from normalised posts: engagement, cadence, format mix, top posts.

Reads the JSON written by fetch_posts.py and prints a markdown block you can paste
straight into the teardown report (section 1 and 2).

Ranking rule per platform (what "top" means):
  instagram -> comments (reach is hidden, comments show intent)
  everything else -> views
Flags:
  comments/likes above 1.5 on a post usually means a "comment WORD to get X" automation.
  a post with more shares than comments is spreading, not being discussed.

Usage:
  python profile_stats.py posts.json [--top 5] [--today YYYY-MM-DD]
Stdlib only.
"""
import argparse
import sys
import datetime as dt
import json
import statistics as st
from collections import Counter


def fmt(n):
    if n is None:
        return "-"
    for unit, div in (("M", 1_000_000), ("K", 1_000)):
        if abs(n) >= div:
            return f"{n / div:.1f}{unit}"
    return str(n)


def er(p):
    if not p.get("views") or p.get("likes") is None:
        return None
    return ((p.get("likes") or 0) + (p.get("comments") or 0) + (p.get("shares") or 0)) / p["views"]


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("posts")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--today", help="reference date for 'days since last post'")
    a = ap.parse_args()
    posts = json.load(open(a.posts, encoding="utf-8"))
    if not posts:
        raise SystemExit("no posts")

    platform = Counter(p["platform"] for p in posts).most_common(1)[0][0]
    key = "comments" if platform == "instagram" else "views"
    dated = sorted(p["posted"] for p in posts if p.get("posted"))
    today = a.today or dt.date.today().isoformat()

    def med(field):
        vals = [p[field] for p in posts if p.get(field) is not None]
        return int(st.median(vals)) if vals else None

    print(f"## Profile snapshot ({platform}, {len(posts)} posts)\n")
    print("| Metric | Value |\n|---|---|")
    print(f"| Window | {dated[0] if dated else '?'} to {dated[-1] if dated else '?'} |")
    if len(dated) >= 2:
        d0, d1 = dt.date.fromisoformat(dated[0]), dt.date.fromisoformat(dated[-1])
        weeks = max((d1 - d0).days / 7, 1 / 7)
        print(f"| Cadence | {len(dated) / weeks:.1f} posts per week |")
        gap = (dt.date.fromisoformat(today) - d1).days
        print(f"| Days since last post | {gap} |")
    for f in ("views", "likes", "comments", "shares"):
        if med(f) is not None:
            print(f"| Median {f} | {fmt(med(f))} |")
    ers = [e for e in (er(p) for p in posts) if e is not None]
    if ers:
        print(f"| Median engagement rate (likes+comments+shares / views) | {st.median(ers) * 100:.1f}% |")
    mix = Counter(p["kind"] for p in posts)
    print(f"| Format mix | {', '.join(f'{k} {v}' for k, v in mix.most_common())} |")

    print(f"\n## Top {a.top} by {key}\n")
    print("| # | Posted | Views | Likes | Comments | Title or caption | Flags |\n|---|---|---|---|---|---|---|")
    ranked = sorted(posts, key=lambda p: p.get(key) or 0, reverse=True)
    for i, p in enumerate(ranked[: a.top], 1):
        flags = []
        if p.get("likes") and p.get("comments") and p["comments"] / p["likes"] > 1.5:
            flags.append("comment-gate CTA likely")
        if p.get("shares") and p.get("comments") is not None and p["shares"] > p["comments"]:
            flags.append("shared more than discussed")
        text = (p.get("title") or p.get("caption") or "").replace("\n", " ").replace("|", "/")[:70]
        print(f"| {i} | {p.get('posted') or '-'} | {fmt(p.get('views'))} | {fmt(p.get('likes'))} | "
              f"{fmt(p.get('comments'))} | {text} | {', '.join(flags) or '-'} |")

    gated = [p for p in posts if p.get("likes") and p.get("comments") and p["comments"] / p["likes"] > 1.5]
    if gated:
        print(f"\n{len(gated)} of {len(posts)} posts have comments above 1.5x likes: check captions for "
              "a 'comment WORD' offer and note what they give away.")


if __name__ == "__main__":
    main()
