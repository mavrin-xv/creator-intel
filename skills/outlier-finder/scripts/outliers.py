#!/usr/bin/env python3
"""Find posts that beat the creator's own baseline, and the patterns they share.

Outlier score = post views / median views of the N posts published before it
(the post itself is never in its own baseline, so one viral post cannot hide).
Shorts and long-form are scored against separate baselines, because they live
in different feeds.

Bands: 5x and up = breakout, 2x to 5x = outlier, under 0.5x = flop.

Also prints:
  - title words and openers that show up more in outliers than in the rest,
  - length and weekday of outliers vs the rest.

Usage:
  python outliers.py posts.json [--window 9] [--min-baseline 3] [--metric views]
                     [--csv out.csv]
Input is the JSON written by creator-teardown/scripts/fetch_posts.py.
Stdlib only.

Your own cut-offs: --config my.json reads the "outliers" section ("breakout",
"outlier" and "flop" scores, "window", "min_baseline"). The shipped defaults are in
templates/creator-intel.example.json at the repo root. Order: flag, then config,
then the built-in values below. No config means the built-in values.
"""
import argparse
import sys
import csv
import datetime as dt
import json
import re
import statistics as st
from collections import Counter

STOP = set("the a an and or of to in on for with is are was it this that you your my i we how why "
           "what my at by from be as not do does vs".split())


DEFAULTS = {
    "breakout": 5,        # score at or above this = BREAKOUT
    "outlier": 2,         # score at or above this = outlier
    "flop": 0.5,          # score under this = flop
    "window": 9,          # prior posts in the baseline
    "min_baseline": 3,    # fewer prior posts than this: fall back to the whole lane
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
    """Copy known positive numbers into CFG; everything else is ignored."""
    for k in DEFAULTS:
        v = cfg.get(k)
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
            CFG[k] = int(v) if k in ("window", "min_baseline") else v


def band(x):
    if x is None:
        return "no baseline"
    if x >= CFG["breakout"]:
        return "BREAKOUT"
    if x >= CFG["outlier"]:
        return "outlier"
    if x < CFG["flop"]:
        return "flop"
    return "normal"


def words(t):
    return [w for w in re.findall(r"[a-z0-9$%']+", (t or "").lower()) if w not in STOP and len(w) > 2]


def opener(t):
    w = re.findall(r"[A-Za-z0-9$%']+", t or "")
    return " ".join(w[:2]).lower() if w else ""


def score(posts, window, min_base, metric):
    by_lane = {}
    for p in posts:
        lane = "short" if p.get("kind") in ("short", "reel") else "long" if p.get("kind") == "long" else p.get("kind", "post")
        by_lane.setdefault(lane, []).append(p)
    rows = []
    for lane, items in by_lane.items():
        items = sorted(items, key=lambda p: (p.get("posted") or "", p.get("id")))
        for i, p in enumerate(items):
            prior = [q[metric] for q in items[max(0, i - window):i] if q.get(metric) is not None]
            if len(prior) < min_base:  # early posts: fall back to all other posts in the lane
                prior = [q[metric] for q in items if q is not p and q.get(metric) is not None]
            base = st.median(prior) if len(prior) >= min_base else None
            val = p.get(metric)
            x = round(val / base, 2) if base and val is not None else None
            rows.append({**p, "lane": lane, "baseline": int(base) if base else None, "score": x, "band": band(x)})
    return rows


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("posts")
    ap.add_argument("--window", type=int, default=None, help="prior posts in the baseline (default 9)")
    ap.add_argument("--min-baseline", type=int, default=None)
    ap.add_argument("--metric", default="views", choices=["views", "likes", "comments", "shares"])
    ap.add_argument("--csv")
    ap.add_argument("--config", help="JSON file with an \"outliers\" section (band cut-offs, window)")
    a = ap.parse_args()
    apply_config(load_config(a.config, "outliers"))
    if a.window is None:
        a.window = CFG["window"]
    if a.min_baseline is None:
        a.min_baseline = CFG["min_baseline"]
    posts = json.load(open(a.posts, encoding="utf-8"))
    rows = score(posts, a.window, a.min_baseline, a.metric)
    rows.sort(key=lambda r: r["score"] or 0, reverse=True)

    print(f"## Outliers by {a.metric} (baseline = median of previous {a.window} in the same lane)\n")
    print("| Score | Band | Lane | Posted | " + a.metric.title() + " | Baseline | Title |\n|---|---|---|---|---|---|---|")
    for r in rows:
        if r["band"] in ("BREAKOUT", "outlier", "flop"):
            t = (r.get("title") or r.get("caption") or "").replace("|", "/").replace("\n", " ")[:70]
            print(f"| {r['score']}x | {r['band']} | {r['lane']} | {r.get('posted') or '-'} | {r.get(a.metric)} | "
                  f"{r['baseline']} | {t} |")

    hits = [r for r in rows if r["band"] in ("BREAKOUT", "outlier")]
    rest = [r for r in rows if r["band"] in ("normal", "flop")]
    counts = Counter(r["band"] for r in rows)
    print(f"\n{counts.get('BREAKOUT', 0)} breakout, {counts.get('outlier', 0)} outlier, "
          f"{counts.get('normal', 0)} normal, {counts.get('flop', 0)} flop, "
          f"{counts.get('no baseline', 0)} without baseline.")

    if hits and rest:
        hw = Counter(w for r in hits for w in set(words(r.get("title") or r.get("caption"))))
        rw = Counter(w for r in rest for w in set(words(r.get("title") or r.get("caption"))))
        lift = [(w, n) for w, n in hw.items() if n >= 2 and n / len(hits) >= 2 * (rw.get(w, 0) + 0.5) / len(rest)]
        print("\n## Patterns in outliers\n")
        print("Words in 2+ outlier titles and at least twice as common as in the rest: "
              + (", ".join(f"{w} ({n})" for w, n in sorted(lift, key=lambda x: -x[1])[:12]) or "none"))
        ops = Counter(opener(r.get("title") or r.get("caption")) for r in hits)
        print("Openers of outlier titles: " + ", ".join(f"'{o}' ({n})" for o, n in ops.most_common(6)))
        for name, f in (("Duration (s)", "duration"),):
            hv = [r[f] for r in hits if r.get(f)]
            rv = [r[f] for r in rest if r.get(f)]
            if hv and rv:
                print(f"{name}: outliers median {int(st.median(hv))}, rest median {int(st.median(rv))}")
        wd = Counter(dt.date.fromisoformat(r["posted"]).strftime("%a") for r in hits if r.get("posted"))
        if wd:
            print("Outlier weekdays: " + ", ".join(f"{d} {n}" for d, n in wd.most_common()))
        print("\nTreat word patterns as leads to check by reading the posts, not as findings: "
              f"{len(hits)} outliers is a small sample.")

    if a.csv:
        cols = ["score", "band", "lane", "posted", a.metric, "baseline", "title", "url"]
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"\nwrote {a.csv}")


if __name__ == "__main__":
    main()
