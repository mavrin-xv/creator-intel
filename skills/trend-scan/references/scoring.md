# Trend scoring

> Shipped example. Replace with your own: see docs/build-your-own-canon.md in the pack repo.
> `trend_score.py` reads its weights from the `trends` section of a config JSON when you pass `--config` (defaults: `templates/creator-intel.example.json`). That JSON is the slot; this page describes the shipped weights.

## Per item
- **Freshness**: 1.0 today, falling in a straight line to 0.2 at the edge of the window (`--days`, 30 by default). Older items are dropped.
- **Engagement**: the item's percentile within its own source (0 to 1). A top Reddit post and a top YouTube video both score near 1.

## Grouping
Items join a trend when their titles share at least `--min-shared` (default 2) content words after stop words are removed. Check the groups by eye: "sourdough starter" and "sourdough pricing" can share one word and still be different stories.

## Per trend
- **Impact**: mean of the items' `impact` (0 to 10, set by you). Blank counts as 5.
- **Confidence**: mean of the items' `confidence`, blank counts as 5, then +1 if the trend appears in 3 or more sources and -2 if it appears in only one.
- **Priority** = impact x confidence (0 to 100).
- **Heat** = mean of freshness x (0.5 + engagement). It breaks ties between trends with the same priority and shows which one is moving now.

| Priority | Band |
|---|---|
| 80 and up | ACT NOW |
| 50 to 79 | this week |
| 20 to 49 | backlog |
| under 20 | skip |

The script also warns when a trend scores 50 or more from a single source.

These weights are defaults, not measured truths. If your niche moves faster or slower, change them in the `trends` section of the config JSON and pass it with `--config`.
