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

Your own weights: --config my.json reads the "trends" section (same keys as
DEFAULTS below, plus "stop_words"). The shipped defaults are in
templates/creator-intel.example.json at the repo root. Order: flag, then config,
then DEFAULTS. No config means DEFAULTS.
"""
import argparse
import sys
import csv
import datetime as dt
import json
import re
from collections import defaultdict

STOP = set("the a an and or of to in on for with is are was it this that you your how why what new "
           "just now get got from by at as be vs who will can its into".split())

DEFAULTS = {
    "days": 30,                    # window; older items are dropped
    "min_shared": 2,               # title words two items must share to group
    "fresh_floor": 0.2,            # freshness at the edge of the window (1.0 today)
    "default_impact": 5,           # blank impact counts as this
    "default_confidence": 5,       # blank confidence counts as this
    "multi_source_min": 3,         # distinct sources that earn the bonus
    "multi_source_bonus": 1,       # added to confidence (cap 10)
    "single_source_penalty": 2,    # taken off confidence when one source only
    "heat_base": 0.5,              # heat = freshness x (heat_base + engagement percentile)
    "bands": [[80, "ACT NOW"], [50, "this week"], [20, "backlog"]],
    "band_below": "skip",
    "single_source_warn": 50,      # warn when a one-source trend reaches this priority
}
CFG = dict(DEFAULTS)


def load_config(path, section):
    """Return one section of the optional JSON config, or {} when no path is given."""
    if not path:
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as e:
        raise SystemExit(f"config: cannot read {path}: {e.strerror}")
    except ValueError as e:
        raise SystemExit(f"config: {path} is not valid JSON ({e})")
    sec = data.get(section) if isinstance(data, dict) else None
    return sec if isinstance(sec, dict) else {}


def apply_config(cfg):
    """Copy known keys with the right type into CFG; everything else is ignored."""
    for k, d in DEFAULTS.items():
        v = cfg.get(k)
        if k == "bands":
            if isinstance(v, list) and v:
                try:
                    CFG[k] = sorted(([float(x[0]), str(x[1])] for x in v), key=lambda x: -x[0])
                except (TypeError, ValueError, IndexError):
                    raise SystemExit('config: "bands" must be a list of [minimum priority, label] pairs')
        elif isinstance(d, str):
            if isinstance(v, str):
                CFG[k] = v
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            CFG[k] = int(v) if k in ("days", "min_shared", "multi_source_min") else v
    if isinstance(cfg.get("stop_words"), list):
        STOP.clear()
        STOP.update(str(w).lower() for w in cfg["stop_words"])


def kw(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2}


def num(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def band(p):
    for floor, name in CFG["bands"]:
        if p >= floor:
            return name
    return CFG["band_below"]


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("items")
    ap.add_argument("--today")
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--min-shared", type=int, default=None, help="title words two items must share to group")
    ap.add_argument("--config", help="JSON file with a \"trends\" section (weights, bands, stop words)")
    a = ap.parse_args()
    apply_config(load_config(a.config, "trends"))
    if a.days is None:
        a.days = CFG["days"]
    if a.min_shared is None:
        a.min_shared = CFG["min_shared"]
    floor = CFG["fresh_floor"]
    warn = CFG["single_source_warn"]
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
        r["fresh"] = max(floor, 1 - (1 - floor) * age / a.days)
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
        imp = sum(num(i.get("impact"), float(CFG["default_impact"])) for i in its) / len(its)
        conf = sum(num(i.get("confidence"), float(CFG["default_confidence"])) for i in its) / len(its)
        if len(srcs) >= CFG["multi_source_min"]:
            conf = min(10, conf + CFG["multi_source_bonus"])
        elif len(srcs) == 1:
            conf = max(0, conf - CFG["single_source_penalty"])
        heat = sum(i["fresh"] * (CFG["heat_base"] + i["eng_pct"]) for i in its) / len(its)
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
    single = [o for o in out if len(o["sources"]) == 1 and o["priority"] >= warn]
    if single:
        print(f"\n{len(single)} trend(s) scored {warn:g}+ from a single source. Look for a second source before acting.")


if __name__ == "__main__":
    main()
