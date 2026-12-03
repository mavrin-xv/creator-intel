#!/usr/bin/env python3
"""Check a competitor evidence pack, and diff it against an earlier one (watch mode).

An evidence pack is markdown. Every bullet line under a "## " section is a claim
and must carry proof: a URL, or a verbatim quote in double quotes followed by
where it came from. Lines tagged UNVERIFIED or NOT FOUND are allowed (and
counted) because a gap you wrote down is better than a guess.

Checks:
  - bullets with no URL, no quote, and no UNVERIFIED / NOT FOUND tag  -> errors
  - quote bank: at least --min-quotes quotes from at least --min-types source types
    (quote lines look like: - "exact words" (review, https://...))
  - required sections present: Positioning, Offer and pricing, Ads, Reviews, Gaps

Watch mode (--baseline old.md): prints claims that are new, and claims that
disappeared, so you see price changes, new ads and dropped offers week to week.

Exit codes: 0 pass, 1 errors found. Usage:
  python evidence_check.py pack.md [--baseline last-month.md] [--min-quotes 25 --min-types 3]
Stdlib only.
"""
import argparse
import re
import sys

URL = re.compile(r"https?://\S+")
QUOTE = re.compile(r"\"[^\"]{8,}\"|“[^”]{8,}”")
TAG = re.compile(r"\b(UNVERIFIED|NOT FOUND)\b")
REQUIRED = ["positioning", "offer", "ads", "reviews", "gaps"]
TYPES = ["review", "reddit", "comment", "forum", "ad", "landing", "support", "interview", "x", "youtube", "tiktok", "app store"]


def claims(text):
    sec, out = None, []
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            sec = line[3:].strip()
        elif re.match(r"^\s*[-*] ", line) and sec:
            out.append((n, sec, line.strip()[2:].strip()))
    return out


def norm(s):
    return re.sub(r"\s+", " ", URL.sub("", s)).strip().lower()


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack")
    ap.add_argument("--baseline")
    ap.add_argument("--min-quotes", type=int, default=25)
    ap.add_argument("--min-types", type=int, default=3)
    a = ap.parse_args()
    text = open(a.pack, encoding="utf-8").read()
    cl = claims(text)
    secs = {s.lower() for _, s, _ in cl} | {l[3:].strip().lower() for l in text.splitlines() if l.startswith("## ")}

    errors = []
    for need in REQUIRED:
        if not any(need in s for s in secs):
            errors.append(f"missing section containing '{need}'")
    unsupported, tagged = [], 0
    for n, sec, c in cl:
        if TAG.search(c):
            tagged += 1
        elif not URL.search(c) and not QUOTE.search(c):
            unsupported.append((n, sec, c))
    for n, sec, c in unsupported:
        errors.append(f"line {n} [{sec}] no URL, quote or UNVERIFIED tag: {c[:90]}")

    quotes = [(n, s, c) for n, s, c in cl if QUOTE.search(c) and "quote" in s.lower()]
    types = set()
    for _, _, c in quotes:
        m = re.search(r"\(([^,)]+)", c[QUOTE.search(c).end():])
        if m:
            t = m.group(1).strip().lower()
            types.add(next((x for x in TYPES if x in t), t))
    print(f"claims: {len(cl)}  with proof: {len(cl) - len(unsupported) - tagged}  "
          f"flagged UNVERIFIED/NOT FOUND: {tagged}  unsupported: {len(unsupported)}")
    print(f"quote bank: {len(quotes)} quotes from {len(types)} source types ({', '.join(sorted(types)) or '-'})")
    if len(quotes) < a.min_quotes:
        errors.append(f"quote bank has {len(quotes)} quotes, need {a.min_quotes}")
    if len(types) < a.min_types:
        errors.append(f"quotes come from {len(types)} source types, need {a.min_types}")

    if a.baseline:
        old = {norm(c) for _, _, c in claims(open(a.baseline, encoding="utf-8").read())}
        new = {norm(c): (s, c) for _, s, c in cl}
        added = [v for k, v in new.items() if k not in old]
        gone = sorted(old - set(new))
        print(f"\n## Changes since baseline: {len(added)} new, {len(gone)} gone")
        for s, c in added:
            print(f"+ [{s}] {c[:120]}")
        for c in gone:
            print(f"- {c[:120]}")

    if errors:
        print("\nFAIL")
        for e in errors:
            print("  " + e)
        sys.exit(1)
    print("\nPASS")


if __name__ == "__main__":
    main()
