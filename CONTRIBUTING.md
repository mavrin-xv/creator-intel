# Contributing

Thanks for helping. Small, tested changes are the easiest to merge.

## Good first contributions

- Field aliases in `fetch_posts.py` for another scraper's export format, with a small sample file.
- Hook and comment patterns for another language, added next to the English ones.
- A second worked example in `examples/` (invented creator, every script run on it, outputs committed).
- Better trend grouping in `trend_score.py`, still standard library only.

## How

1. Open an issue first for anything that changes the post schema or the outlier formula.
2. Keep the free path working without any account or key. Paid sources stay optional, through environment variables.
3. Run the commands listed in `AGENTS.md`. Paste their output in the pull request.
4. Plain English. No hype words, no invented numbers. If a number is in the docs, say where it came from.
5. Public data only. No code that logs in as someone else or scrapes private profiles.

## Credit

If your change is based on someone else's method or repo, add it to the Credits section of the README with the URL and license.
