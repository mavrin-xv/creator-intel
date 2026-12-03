---
name: outlier-finder
description: Finds the posts that beat a creator's own baseline (views divided by the median of the previous nine posts in the same lane, Shorts and long-form apart) and the title, opener, length and weekday patterns those outliers share, then turns them into packaging ideas. Works on any channel or profile fetched with creator-teardown. Use when the user asks "which videos overperformed", "find their outliers", "what went viral for them", "what topics work in this niche", "give me video ideas that are proven", "1of10 style outliers", or wants titles modelled on what already works.
---

# Outlier finder

Raw views reward big channels. An outlier score compares each post to the same creator's normal, so a 2,000-view video on a 400-view channel shows up and a 900K video on a 1M channel does not.

## Inputs

- `posts.json` from `creator-teardown/scripts/fetch_posts.py` (any platform). For niche research, fetch 3 to 10 channels and run each.
- At least 12 posts per lane, ideally 30 or more.

## Procedure

1. **Score.** `python3 scripts/outliers.py posts.json --csv work/outliers.csv`.
   - Default metric is views. Use `--metric comments` for Instagram or when views are hidden.
   - The baseline excludes the post itself and uses only earlier posts, so a viral post cannot lower its own score. Method and edge cases: [references/outlier-method.md](references/outlier-method.md).
2. **Read the outliers, not the table.** Open each BREAKOUT and outlier post. Note the topic, the promise in the title, the thumbnail or first frame, and the first line.
3. **Check the patterns** the script prints (title words, openers, length, weekday). With fewer than 10 outliers these are leads, not findings. Confirm each against the posts you read.
4. **Name the reason** for each outlier in one line: topic demand, packaging, format, timing, or an outside push (a collab, news, a repost). Outside pushes are not repeatable; mark them.
5. **Turn into ideas.** For each repeatable reason, write 3 packaging candidates for the user's niche with the skeletons in [references/packaging-skeletons.md](references/packaging-skeletons.md). Title and first frame come before the script. The shipped skeletons are an example: if the user has a hook canon (`templates/hook-canon.md`, filled), use its skeletons first. How to build one: see `docs/build-your-own-canon.md` in the pack repo.

## Hard rules

- Never call a single post a pattern. A pattern needs 2 or more outliers.
- Keep lanes apart. A Short at 3x is not comparable to a long video at 3x.
- Say the sample size next to every pattern ("4 of 7 outliers open with a number").
- Flops matter too: a topic that flopped twice is a "skip" for the user.

## Output

```
OUTLIERS:   table (score, band, lane, date, title, url)
WHY:        one line per outlier, tagged repeatable or one-off
PATTERNS:   2 to 4 lines with counts
IDEAS:      3 per repeatable pattern, each a title + first frame + first line
SKIP:       topics or formats that flopped
```
