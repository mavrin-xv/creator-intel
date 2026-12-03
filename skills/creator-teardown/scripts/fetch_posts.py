#!/usr/bin/env python3
"""Fetch a creator's recent posts and normalise them into one JSON schema.

Every other script in this pack reads the output of this one.

Providers (pick with --provider):
  ytdlp   default, free. Calls the yt-dlp CLI (must be installed: pip install yt-dlp).
          Works for YouTube channels, TikTok profiles, and single video URLs on
          1000+ sites. Instagram profiles usually need cookies (see --cookies).
  file    any JSON or JSON-lines file you already have: a yt-dlp dump, or an export
          from a paid scraper (Apify, ScrapeCreators, Bright Data...). Field names are
          mapped through an alias table, so most exports work as they are.
  http    a GET request to a scraper API you pay for. The URL comes from env
          CI_HTTP_URL with {handle} and {limit} placeholders; extra headers come from
          env CI_HTTP_HEADERS as JSON, e.g. '{"x-api-key": "..."}'. Keys never go in files.

Output schema (one object per post):
  id, platform, url, title, caption, posted (YYYY-MM-DD), views, likes, comments,
  shares, duration (seconds), kind (short | long | reel | carousel | photo | post)

Usage:
  python fetch_posts.py https://www.youtube.com/@somechannel/videos --limit 30 -o posts.json
  python fetch_posts.py @somecreator --platform tiktok --limit 20 -o posts.json
  python fetch_posts.py --provider file export.json -o posts.json
  python fetch_posts.py --provider http somecreator --limit 30 -o posts.json

Stdlib only (plus the yt-dlp binary for the default provider).
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import urllib.request

ALIASES = {
    "id": ["id", "video_id", "shortcode", "aweme_id", "post_id", "pk"],
    "url": ["webpage_url", "url", "post_url", "share_url", "video_url", "link", "permalink"],
    "title": ["title", "fulltitle", "name"],
    "caption": ["description", "caption", "desc", "text", "full_text"],
    "views": ["view_count", "views", "playCount", "play_count", "video_view_count",
              "videoViewCount", "viewCount", "plays"],
    "likes": ["like_count", "likes", "diggCount", "digg_count", "likesCount", "likeCount",
              "favorite_count"],
    "comments": ["comment_count", "comments", "commentCount", "commentsCount", "reply_count"],
    "shares": ["repost_count", "share_count", "shares", "shareCount", "retweet_count"],
    "duration": ["duration", "video_duration", "videoDuration", "length_seconds"],
    "posted": ["upload_date", "timestamp", "taken_at", "create_time", "createTime",
               "created_at", "publishedAt", "published_at", "date"],
    "platform": ["extractor_key", "platform", "extractor"],
}


def pick(item, key):
    for k in ALIASES[key]:
        v = item.get(k)
        if v not in (None, ""):
            return v
    return None


def to_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def to_date(v):
    if v is None:
        return None
    s = str(v)
    if s.isdigit() and len(s) == 8:
        return f"{s[:4]}-{s[4:6]}-{s[6:]}"
    if s.isdigit() and len(s) >= 9:  # unix seconds (or ms)
        n = int(s) / (1000 if len(s) >= 13 else 1)
        return dt.datetime.fromtimestamp(n, dt.timezone.utc).strftime("%Y-%m-%d")
    return s[:10]


def guess_platform(item, url):
    p = (pick(item, "platform") or "").lower()
    u = (url or "").lower()
    for name in ("youtube", "tiktok", "instagram", "twitter", "x.com", "facebook", "threads"):
        if name in p or name in u:
            return "x" if name in ("twitter", "x.com") else name
    return p or "unknown"


def guess_kind(item, platform, url, duration, hint=None):
    if item.get("_type") == "playlist" or item.get("entries") or item.get("carousel_media"):
        return "carousel"
    u = (url or "").lower()
    if platform == "youtube":
        if hint == "short" or "/shorts/" in u or (duration is not None and duration <= 60):
            return "short"
        return "long"
    if platform == "instagram":
        return "reel" if duration else "photo"
    if platform == "tiktok":
        return "short"
    return "post"


def normalise(item, hint=None):
    url = pick(item, "url")
    dur = to_int(pick(item, "duration"))
    plat = guess_platform(item, url)
    return {
        "id": str(pick(item, "id") or url or ""),
        "platform": plat,
        "url": url,
        "title": (pick(item, "title") or "").strip(),
        "caption": (pick(item, "caption") or "").strip(),
        "posted": to_date(pick(item, "posted")),
        "views": to_int(pick(item, "views")),
        "likes": to_int(pick(item, "likes")),
        "comments": to_int(pick(item, "comments")),
        "shares": to_int(pick(item, "shares")),
        "duration": dur,
        "kind": guess_kind(item, plat, url, dur, hint),
    }


def load_any(text):
    text = text.strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    if isinstance(data, dict):
        for k in ("items", "data", "videos", "posts", "entries", "aweme_list", "results"):
            if isinstance(data.get(k), list):
                return data[k]
        return [data]
    return data


def handle_to_url(handle, platform):
    h = handle.lstrip("@")
    if handle.startswith("http"):
        return handle
    return {
        "youtube": f"https://www.youtube.com/@{h}/videos",
        "shorts": f"https://www.youtube.com/@{h}/shorts",
        "tiktok": f"https://www.tiktok.com/@{h}",
        "instagram": f"https://www.instagram.com/{h}/",
        "x": f"https://x.com/{h}",
    }[platform]


def from_ytdlp(url, limit, cookies, flat):
    exe = shutil.which("yt-dlp")
    cmd = [exe] if exe else [sys.executable, "-m", "yt_dlp"]
    cmd += ["--dump-json", "--skip-download", "--ignore-errors", "--no-warnings",
            "--playlist-end", str(limit)]
    if flat:
        cmd.append("--flat-playlist")
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    cmd.append(url)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=900)
    except FileNotFoundError:
        sys.exit("yt-dlp not found. Install it with: pip install yt-dlp")
    if out.returncode and not out.stdout.strip():
        sys.exit("yt-dlp failed:\n" + out.stderr[-1500:])
    return load_any(out.stdout)


def from_http(handle, limit):
    tpl = os.environ.get("CI_HTTP_URL")
    if not tpl:
        sys.exit("Set CI_HTTP_URL, e.g. https://api.example.com/v1/tiktok/profile?handle={handle}")
    headers = json.loads(os.environ.get("CI_HTTP_HEADERS", "{}"))
    req = urllib.request.Request(tpl.format(handle=handle.lstrip("@"), limit=limit), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return load_any(r.read().decode("utf-8"))
    except OSError as e:
        sys.exit(f"http provider failed ({e}). Check CI_HTTP_URL and CI_HTTP_HEADERS.")


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("target", help="URL, @handle, or (with --provider file) a JSON file path")
    p.add_argument("--provider", choices=["ytdlp", "file", "http"], default="ytdlp")
    p.add_argument("--platform", choices=["youtube", "shorts", "tiktok", "instagram", "x"],
                   default="youtube", help="used to turn a bare @handle into a URL")
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--cookies", help="browser to read cookies from for yt-dlp (chrome, firefox...)")
    p.add_argument("--flat", action="store_true", help="fast listing; some counts may be missing")
    p.add_argument("-o", "--out", help="write JSON here (default: stdout)")
    a = p.parse_args()

    if a.provider == "file":
        if not os.path.isfile(a.target):
            sys.exit(f"--provider file: no such file: {a.target}")
        with open(a.target, encoding="utf-8") as f:
            raw = load_any(f.read())
    elif a.provider == "http":
        raw = from_http(a.target, a.limit)
    else:
        raw = from_ytdlp(handle_to_url(a.target, a.platform), a.limit, a.cookies, a.flat)

    hint = "short" if ("/shorts" in a.target or a.platform == "shorts") else None
    posts = [normalise(i, hint) for i in raw if isinstance(i, dict)][: a.limit]
    missing = sum(1 for x in posts if x["views"] is None and x["likes"] is None)
    text = json.dumps(posts, ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"{len(posts)} posts -> {a.out}", file=sys.stderr)
    else:
        print(text)
    if missing:
        print(f"note: {missing} posts have no view or like counts (try without --flat, or "
              "another provider)", file=sys.stderr)
    if not posts:
        sys.exit(2)


if __name__ == "__main__":
    main()
