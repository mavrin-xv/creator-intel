#!/usr/bin/env python3
"""Score 30-day research items and group them into trends you can act on.

Input CSV columns (header row required; extra columns are kept):
  date, source, url, title, engagement, impact, confidence
    date        YYYY-MM-DD the item was posted
    source      reddit, youtube, tiktok, x, hn, news, web ...
    engagement  any number the source gives (upvotes, views, likes); optional
    impact      0-10, your judgement: how much it would change what we make or sell
    confidence  0-10, your judgement: how sure we are it is real and not one loud post
                (blank impact or confidence counts as 5)

Per item:  freshness = 1.0 for today, falling linearly to 0.2 at --days old.
           eng_pct   = percentile of engagement inside its own source (0-1),
                       because 500 upvotes and 500 views are not the same thing.
Per trend (items grouped by shared title words):
           Priority = Impact x Confidence (0-100), with confidence raised by 1
           (cap 10) when the trend shows up in 3+ distinct sources, and lowered by 2
           when it rests on one source only.
Bands: 80+ act now, 50-79 this week, 20-49 backlog, under 20 skip.

Usage:
  python trend_score.py items.csv [--today YYYY-MM-DD] [--days 30] [--min-shared 2]
Stdlib only.
"""
import argparse
import sys
import csv
import datetime as dt
import re
from collections import defaultdict

STOP = set("the a an and or of to in on for with is are was it this that you your how why what new "
           "just now get got from by at as be vs who will can its into".split())


def kw(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2}


def num(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def band(p):
    return "ACT NOW" if p >= 80 else "this week" if p >= 50 else "backlog" if p >= 20 else "skip"


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("items")
    ap.add_argument("--today")
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--min-shared", type=int, default=2, help="title words two items must share to group")
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    rows = list(csv.DictReader(open(a.items, encoding="utf-8")))

    kept = []
    for r in rows:
        try:
            age = (today - dt.date.fromisoformat(r["date"][:10])).days
        except (KeyError, ValueError):
            age = a.days
        if age > a.days:
            continue
        r["age"] = age
        r["fresh"] = max(0.2, 1 - 0.8 * age / a.days)
        r["kw"] = kw(r.get("title", ""))
        kept.append(r)
    dropped = len(rows) - len(kept)

    by_src = defaultdict(list)
    for r in kept:
        by_src[r.get("source", "?")].append(num(r.get("engagement")))
    for r in kept:
        vals = sorted(by_src[r.get("source", "?")])
        e = num(r.get("engagement"))
        r["eng_pct"] = sum(v <= e for v in vals) / len(vals) if vals else 0

    groups = []
    for r in sorted(kept, key=lambda r: -(r["fresh"] + r["eng_pct"])):
        for g in groups:
            if len(r["kw"] & g["kw"]) >= a.min_shared:
                g["items"].append(r)
                g["kw"] |= r["kw"]
                break
        else:
            groups.append({"kw": set(r["kw"]), "items": [r]})

    out = []
    for g in groups:
        its = g["items"]
        srcs = {i.get("source") for i in its}
        imp = sum(num(i.get("impact"), 5.0) for i in its) / len(its)
        conf = sum(num(i.get("confidence"), 5.0) for i in its) / len(its)
        if len(srcs) >= 3:
            conf = min(10, conf + 1)
        elif len(srcs) == 1:
            conf = max(0, conf - 2)
        heat = sum(i["fresh"] * (0.5 + i["eng_pct"]) for i in its) / len(its)
        common = set.intersection(*(i["kw"] for i in its)) if len(its) > 1 else its[0]["kw"]
        label = its[0].get("title", "")[:60]
        out.append({"label": label, "common": sorted(common)[:5], "n": len(its), "sources": sorted(srcs),
                    "impact": round(imp, 1), "conf": round(conf, 1), "priority": round(imp * conf),
                    "heat": round(heat, 2), "urls": [i.get("url") for i in its][:3]})
    out.sort(key=lambda o: (-o["priority"], -o["heat"]))

    print(f"## Trends, last {a.days} days to {today} ({len(kept)} items, {dropped} older dropped)\n")
    print("| Priority | Band | Trend | Items | Sources | Impact | Conf | Heat |\n|---|---|---|---|---|---|---|---|")
    for o in out:
        print(f"| {o['priority']} | {band(o['priority'])} | {o['label'].replace('|', '/')} | {o['n']} | "
              f"{', '.join(o['sources'])} | {o['impact']} | {o['conf']} | {o['heat']} |")
    print("\nEvidence for the top 3:")
    for o in out[:3]:
        print(f"- {o['label']}: " + " ".join(u for u in o["urls"] if u))
    single = [o for o in out if len(o["sources"]) == 1 and o["priority"] >= 50]
    if single:
        print(f"\n{len(single)} trend(s) scored 50+ from a single source. Look for a second source before acting.")


if __name__ == "__main__":
    main()
