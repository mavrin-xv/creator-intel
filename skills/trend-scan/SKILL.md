---
name: trend-scan
description: Runs a 30-day trend scan for a niche across Reddit, YouTube, TikTok, X, Hacker News, news and search, scores each item by freshness and engagement within its source, groups items into trends, and ranks them by impact times confidence with extra weight for trends seen in three or more sources. Use when the user asks "what's trending in X", "what are people talking about this month", "find trends for my niche", "last 30 days in X", "what should I make content about", "is this topic hot", or wants topics before planning a content calendar.
---

# Trend scan

A trend is the same topic showing up in several unrelated places in the same few weeks. One viral post is not a trend.

## Inputs

- Niche or topic, in 1 to 5 words.
- The user's audience and offer, so impact can be judged.
- Window: 30 days by default.

## Procedure

1. **Plan queries.** Write 6 to 10 queries from [references/query-plan.md](references/query-plan.md): the topic, its problems, its tools, its people, and "vs" pairs.
2. **Collect.** For each source, record date, source, url, title, engagement into a CSV (template `templates/trend-items.csv`, repo root). Free ways to collect:
   - YouTube and TikTok: `yt-dlp --flat-playlist --dump-json "ytsearch30:<query>"` (or a hashtag page), then keep upload date and view count.
   - Reddit: `https://www.reddit.com/r/<sub>/search.json?q=<query>&restrict_sr=1&t=month&sort=top` (no login for public subs; send a descriptive user agent).
   - Hacker News: `https://hn.algolia.com/api/v1/search?query=<query>&numericFilters=created_at_i><unix>`.
   - X and news: web search with a date filter, or a scraper export.
   If the last30days skill is installed, run it first and paste its items into the CSV; this pack does the scoring step only.
3. **Judge impact.** For each item, set `impact` 1 to 10: how much it matters to the user's audience and offer. Set `confidence` 1 to 10 if you have a reason (a primary source, numbers). Leave blank to use the defaults.
4. **Score.** `python3 scripts/trend_score.py work/trend-items.csv --days 30`. Items are grouped into trends by shared title words; method in [references/scoring.md](references/scoring.md). The weights and bands are a shipped example: with your own, add `--config work/creator-intel.json` (defaults in `templates/creator-intel.example.json`, repo root); see `docs/build-your-own-canon.md` in the pack repo.
5. **Read the top trends.** Open at least two items per trend. Write one line: what changed, who cares, why now.
6. **Act.** For ACT NOW and this-week trends, write 2 content angles each, using the user's offer.

## Hard rules

- Every trend cites at least two URLs.
- A single-source trend never ranks above "this week" without the user's say-so.
- Dates are required. An item with no date is dropped by the script.
- Engagement is compared only within the same source. 500 upvotes and 500K views are not the same unit.

## Output

```
TRENDS:     table (priority, band, trend, sources, items, top url)
WHY NOW:    one line per trend in the top 5
ANGLES:     2 per ACT NOW / this-week trend
SKIPPED:    trends that scored high but do not fit the audience, and why
```
