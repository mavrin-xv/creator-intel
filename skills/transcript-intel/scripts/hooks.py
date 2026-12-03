#!/usr/bin/env python3
"""Cut the hook out of each transcript or caption and label its type.

The hook is the first spoken line (first 3 seconds of a packed transcript, or the
first sentence of a caption/title). Each hook gets one or more labels from a
rule table, plus a few measurable traits. The labels are a first pass for a
human or an agent to correct, not a verdict.

Hook types:
  number       a specific count, price or time ("3 mistakes", "$40", "in 7 days")
  question     asks the viewer something
  provocation  attacks a belief ("stop", "you're doing it wrong", "nobody tells you")
  promise      states the payoff ("how to", "here's how", "you'll never")
  story        starts in a moment ("last week", "I was", "when I")
  shock        extreme or surprising claim ("worst", "never", "insane")
  fact         a claim about the world ("most people", "X percent", "the reason")
  pov          role or scene framing ("pov:", "if you're a")
  contrast     before/after or X vs Y

Usage:
  python hooks.py transcripts/*.txt             packed transcripts (first 3 s)
  python hooks.py --posts posts.json            titles/captions from fetch_posts.py
  python hooks.py --text "Stop proofing your dough in the fridge."
Add --json for machine-readable output. Stdlib only.

Your own rule table: --config my.json reads the "hooks" section ("rules" as a list
of {"name", "pattern"}, and "seconds"). The shipped defaults are in
templates/creator-intel.example.json at the repo root. Order: flag, then config,
then the built-in table below. No config means the built-in table.
"""
import argparse
import json
import re
import sys
from collections import Counter

RULES = [
    ("number", r"(\$\s?\d|\b\d+([\.,]\d+)?\s?(k|m|%|x)?\b|\b(two|three|four|five|six|seven|eight|nine|ten|twelve|hundred)\s+\w+s\b)"),
    ("question", r"(\?|^(why|how|what|who|when|which|ever|do you|did you|have you|are you|is it|can you|would you)\b)"),
    ("provocation", r"(^don'?t\b|\b(stop|quit|never do|wrong|lie|lies|lying|than you think|myth|overrated|nobody (tells|talks)|no one (tells|talks)|unpopular|hot take|you're not|you are not)\b)"),
    ("promise", r"\b(how to|here'?s how|you'?ll|you will|the secret|the trick|the only|step by step|guide|learn|without)\b"),
    ("story", r"^(last (week|month|year|night)|yesterday|i (was|got|spent|tried|quit|lost|made|built|started)|when i|my (first|biggest)|so i|this is how i)\b"),
    ("shock", r"\b(worst|insane|crazy|shocking|never|banned|illegal|disaster|ruined|died|fired|broke)\b"),
    ("fact", r"\b(most people|\d+\s?(%|percent)|the reason|science|research|study|studies|data|actually)\b"),
    ("pov", r"^(pov|if you'?re a|if you are a|me when|when you)\b"),
    ("contrast", r"\b(vs\.?|versus|before and after|instead of|but actually|not .+ but)\b"),
]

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


def load_rules(items, what):
    """Turn [{"name": ..., "pattern": ...}, ...] from the config into (name, regex) pairs."""
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict) or not it.get("name") or not isinstance(it.get("pattern"), str):
            raise SystemExit(f"config: each {what} needs a name and a pattern")
        try:
            re.compile(it["pattern"])
        except re.error as e:
            raise SystemExit(f"config: bad regex in {what} '{it['name']}': {e}")
        out.append(it)
    return out


def hook_from_packed(text, seconds=3.0):
    out = []
    for line in text.splitlines():
        m = re.match(r"\[(\d+\.\d+)-(\d+\.\d+)\]\s*(.*)", line)
        if not m:
            continue
        if float(m.group(1)) > seconds and out:
            break
        out.append(m.group(3))
    return " ".join(out).strip() if out else first_sentence(text)


def first_sentence(text):
    t = re.sub(r"\s+", " ", (text or "").strip())
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    return (m.group(1) if m else t)[:200]


def label(h):
    low = h.lower().strip()
    tags = [name for name, rx in RULES if re.search(rx, low)]
    return tags or ["statement"]


def traits(h):
    w = h.split()
    return {"words": len(w), "you": bool(re.search(r"\byou(r|'re)?\b", h.lower())),
            "first_person": bool(re.search(r"\b(i|my|i'm|i've)\b", h.lower())),
            "has_number": "number" in label(h)}


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--posts")
    ap.add_argument("--text", action="append")
    ap.add_argument("--seconds", type=float, default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--config", help="JSON file with a \"hooks\" section (rules, seconds)")
    a = ap.parse_args()

    cfg = load_config(a.config, "hooks")
    rules = load_rules(cfg.get("rules"), "hook rule")
    if rules:
        RULES[:] = [(r["name"], r["pattern"]) for r in rules]
    if a.seconds is None:
        a.seconds = float(cfg["seconds"]) if isinstance(cfg.get("seconds"), (int, float)) else 3.0

    items = []
    for f in a.files:
        items.append((f, hook_from_packed(open(f, encoding="utf-8").read(), a.seconds)))
    if a.posts:
        for p in json.load(open(a.posts, encoding="utf-8")):
            items.append((p.get("url") or p.get("id"), first_sentence(p.get("title") or p.get("caption"))))
    for t in a.text or []:
        items.append(("text", first_sentence(t)))
    if not items:
        ap.error("nothing to read: give files, --posts or --text")

    rows = [{"source": s, "hook": h, "types": label(h), **traits(h)} for s, h in items if h]
    if a.json:
        json.dump(rows, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return
    print("| Hook | Types | Words |\n|---|---|---|")
    for r in rows:
        print(f"| {r['hook'].replace('|', '/')} | {', '.join(r['types'])} | {r['words']} |")
    c = Counter(t for r in rows for t in r["types"])
    print("\nType counts: " + ", ".join(f"{k} {v}" for k, v in c.most_common()))
    avg = sum(r["words"] for r in rows) / len(rows)
    print(f"Average hook length: {avg:.1f} words. 'you' in {sum(r['you'] for r in rows)} of {len(rows)}; "
          f"a number in {sum(r['has_number'] for r in rows)} of {len(rows)}.")


if __name__ == "__main__":
    main()
