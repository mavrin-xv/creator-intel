---
name: creator-teardown
description: Turns a creator handle or profile URL (YouTube, TikTok, Instagram, X) into a teardown report with profile metrics, outlier posts, transcripts of the top videos, hook deconstruction, CTA and lead magnet, content patterns, comment insights, and a "what to copy, what to skip" list. It is the entry point of the pack and calls the other skills in order. Use when the user drops a handle or URL and says "analyze @handle", "tear down this creator", "research this profile", "what's their strategy", "how does this account grow", "what hooks do they use", "study this competitor's content", or "do what they do".
---

# Creator teardown

One handle in, one report out that says why the account works and what to copy. Every number in the report comes from a script run on fetched data; every quote is verbatim from a transcript, caption or comment.

## Inputs

- A handle or URL. If only `@name` is given, ask for the platform or try YouTube first.
- Optional: the user's own niche and offer, so "what to copy" is specific to them.
- Optional: post count (default 30) and whether to transcribe (default: top 5 by the platform ranking rule).

## Procedure

1. **Fetch.** `python3 scripts/fetch_posts.py <url or @handle> --platform <p> --limit 30 -o work/posts.json`.
   - Free path is yt-dlp. Instagram profiles often need `--cookies chrome`; if that fails, ask the user for an export from any scraper and use `--provider file export.json`. Provider details: [references/data-sources.md](references/data-sources.md).
   - Stop and tell the user if fewer than 8 posts come back: the stats below need a baseline.
2. **Snapshot.** `python3 scripts/profile_stats.py work/posts.json` gives cadence, medians, engagement rate, format mix and the top posts. It ranks Instagram by comments and other platforms by views ([references/platform-notes.md](references/platform-notes.md)).
3. **Outliers.** Run the `outlier-finder` skill on the same file. The outliers, not the top posts by raw views, are what you transcribe, because they show what beats this creator's own normal.
4. **Transcribe and cut hooks.** Run `transcript-intel` on the top 3 to 5 outliers. Read the full transcripts, not just the hooks.
5. **Comments.** Run `comment-mining` on the two best outliers. Look for the comment-gate word if `profile_stats.py` flagged posts with comments above 1.5x likes.
6. **Find the money.** Read the bio, pinned posts, captions and link in bio. Name the monetization model (course, community, product, services, sponsors, affiliate), the lead magnet, and the CTA mechanics. If none is visible, write "not visible" rather than guessing.
7. **Write the report** with `templates/teardown.md` (repo root; the installer also copies it into this skill folder). Sections and what goes in each: [references/five-dimensions.md](references/five-dimensions.md).
8. **Adapt.** If the user keeps a hook canon (`templates/hook-canon.md`, filled from their own account and reference creators; see `docs/build-your-own-canon.md` in the pack repo), check each move against it and say which shapes are new to it. End with 3 to 5 moves the user can make this week, each tied to a finding with its evidence ("Their 'nobody tells you' hooks score 3x to 5x; try it on your three most common beginner mistakes").

## Hard rules

- No metric without a source. If a number came from the script, say which; if it is the user's or your estimate, label it.
- Quote hooks and CTAs verbatim. Do not clean up grammar.
- Separate what is proven (outlier at 2x or more, repeated across posts) from one-off luck (one viral post).
- Never copy content. "What to copy" means the structure, angle or mechanic, written for the user's niche.
- Public data only. Do not log in to other people's accounts, and do not scrape private profiles.

## Output

A markdown report in this order: Snapshot, Outliers, Hooks, Structure, Comments and audience language, Monetization and CTA, What to copy, What to skip, Open questions. Keep it under two screens; put raw tables in an appendix.

## Failure modes

| Symptom | Fix |
|---|---|
| yt-dlp returns 0 posts for Instagram | Use `--cookies <browser>` or a scraper export with `--provider file` |
| Counts are missing | Drop `--flat`; some platforms only give counts on full metadata |
| Every post looks like an outlier | Fewer than 9 prior posts in the lane; fetch more history |
| Whisper is slow | Use `--model base` for hooks only; it is accurate enough for the first 3 seconds |
