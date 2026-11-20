#!/usr/bin/env python3
"""Sort comments into questions, objections, requests, pains, praise and CTA replies,
and build a verbatim quote bank.

Input: a JSON list of comments. Works with
  - yt-dlp:  yt-dlp --write-comments --skip-download -o c URL  -> c.info.json ("comments" key)
  - any scraper export with text/likes fields (text, comment, body, content / like_count, likes, diggCount)
  - a plain .txt file, one comment per line

Output: counts per bucket, the top comments per bucket by likes, repeated phrases,
and (with --bank) a quote-bank YAML you can append to across creators.

Usage:
  python mine_comments.py c.info.json [--top 5] [--bank quotes.yaml --source-url URL]
Stdlib only.
"""
import argparse
import sys
import json
import re
from collections import Counter

BUCKETS = [
    ("cta_reply", r"^\s*[\"']?[A-Z]{3,12}[\"']?\s*[.!]*\s*$|^\s*(send|link|info|guide|me)\s*[.!]*\s*$"),
    ("request", r"\b(please (make|do|show)|can you (make|do|show)|part 2|next video|do one on|tutorial on|more of)\b"),
    ("question", r"\?|^(how|what|where|which|why|can|does|do|is|are|will|should)\b"),
    ("objection", r"\b(too expensive|expensive|overpriced|scam|doesn'?t work|didn'?t work|not true|fake|clickbait|but what about|no way|i doubt|misleading)\b"),
    ("pain", r"\b(i struggle|struggling|i can'?t|i couldn'?t|always fails?|keeps? (failing|happening)|frustrat|i hate when|my .* (won'?t|doesn'?t|never))\b"),
    ("praise", r"\b(love|great|amazing|best|thank|helpful|finally|genius|so good)\b"),
]

TEXT_KEYS = ["text", "comment", "body", "content", "message"]
LIKE_KEYS = ["like_count", "likes", "diggCount", "digg_count", "likeCount", "votes"]


def get(d, keys):
    for k in keys:
        if d.get(k) not in (None, ""):
            return d[k]
    return None


def load(path):
    raw = open(path, encoding="utf-8").read()
    if path.lower().endswith(".txt"):
        return [{"text": l.strip(), "likes": 0} for l in raw.splitlines() if l.strip()]
    data = json.loads(raw)
    if isinstance(data, dict):
        data = data.get("comments") or data.get("items") or data.get("data") or []
    out = []
    for c in data:
        if isinstance(c, str):
            out.append({"text": c, "likes": 0})
        elif isinstance(c, dict) and get(c, TEXT_KEYS):
            out.append({"text": str(get(c, TEXT_KEYS)).strip(),
                        "likes": int(get(c, LIKE_KEYS) or 0)})  # usernames are never kept
    return out


def bucket(text):
    t = text.strip()
    for name, rx in BUCKETS:
        flags = 0 if name == "cta_reply" else re.I
        if re.search(rx, t if name == "cta_reply" else t.lower(), flags):
            return name
    return "other"


def ngrams(text, n=3):
    w = re.findall(r"[a-z']+", text.lower())
    return [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]


def yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comments")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--bank", help="append quotes to this YAML file")
    ap.add_argument("--source-url", default="", help="URL of the post the comments came from")
    ap.add_argument("--source-type", default="comment")
    a = ap.parse_args()

    cs = load(a.comments)
    if not cs:
        raise SystemExit("no comments found")
    for c in cs:
        c["bucket"] = bucket(c["text"])
    cnt = Counter(c["bucket"] for c in cs)
    print(f"## Comment mining ({len(cs)} comments)\n")
    print("| Bucket | Count | Share |\n|---|---|---|")
    for b, _ in BUCKETS + [("other", "")]:
        if cnt.get(b):
            print(f"| {b} | {cnt[b]} | {cnt[b] * 100 // len(cs)}% |")

    for b, _ in BUCKETS:
        top = sorted((c for c in cs if c["bucket"] == b), key=lambda c: -c["likes"])[: a.top]
        if top and b != "cta_reply":
            print(f"\n### {b}\n")
            for c in top:
                print(f"- \"{c['text'][:220]}\" ({c['likes']} likes)")

    if cnt.get("cta_reply"):
        words = Counter(c["text"].strip(" .!\"'").upper() for c in cs if c["bucket"] == "cta_reply")
        print("\n### Comment-gate words\n")
        print(", ".join(f"{w} x{n}" for w, n in words.most_common(5))
              + "\nA repeated one-word reply means the creator runs a 'comment WORD' offer. Find what it delivers.")

    grams = Counter(g for c in cs for g in set(ngrams(c["text"])))
    rep = sorted(((g, n) for g, n in grams.items() if n >= 3), key=lambda x: (-x[1], x[0]))[:10]
    if rep:
        print("\n### Phrases the audience repeats (3+ comments)\n")
        print(", ".join(f"\"{g}\" x{n}" for g, n in rep))

    if a.bank:
        keep = [c for c in cs if c["bucket"] in ("question", "objection", "pain", "request") and len(c["text"]) > 15]
        with open(a.bank, "a", encoding="utf-8") as f:
            for c in sorted(keep, key=lambda c: -c["likes"]):
                f.write(f"- quote: {yaml_quote(c['text'])}\n  bucket: {c['bucket']}\n  likes: {c['likes']}\n"
                        f"  source_type: {a.source_type}\n  source_url: {a.source_url}\n")
        print(f"\nappended {len(keep)} quotes to {a.bank}")


if __name__ == "__main__":
    main()
