# Outlier method

## Formula
`score = views of post / median(views of the previous N posts in the same lane)`, N = 9 by default.

- **Previous posts only.** A video published today is judged against what the channel did before it, which is what the audience and the algorithm had seen.
- **Median, not mean.** One viral post would pull a mean up and hide the next outlier.
- **Excludes itself.** The post never sits in its own baseline.
- **Lanes.** Shorts and Reels are one lane, long-form another, carousels and photos their own. Feeds and audiences differ.
- **Early posts.** When a post has fewer than 3 earlier posts in its lane, the baseline falls back to the median of all other posts in the lane. Treat those scores with care.

## Bands
| Score | Band | Meaning |
|---|---|---|
| 5x and up | BREAKOUT | Study first |
| 2x to 5x | outlier | Worth reading |
| 0.5x to 2x | normal | The channel's usual range |
| under 0.5x | flop | Topic or packaging to avoid |

These cut-offs are conventions used by most outlier tools, not laws. Adjust with your own data: put `breakout`, `outlier` and `flop` in the `outliers` section of a config JSON and pass it with `--config` (defaults: `templates/creator-intel.example.json`).

## Age bias
A post from yesterday has not finished collecting views. Ignore scores for posts younger than 7 days (Shorts, TikTok) or 28 days (long-form) unless they are already above 2x.

## Niche mode
To find proven topics in a niche, run the script per channel, then pool all outliers and group by topic. A topic that is an outlier on 2 or more unrelated channels is demand, not one creator's luck.

## YouTube Data API (optional)
yt-dlp is enough for most channels. For very large histories, the YouTube Data API v3 (`search.list`, `videos.list`) returns the same fields with your own key in `YOUTUBE_API_KEY`. Save the response and run `fetch_posts.py --provider file` on it.
