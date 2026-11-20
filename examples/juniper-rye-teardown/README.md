# Example: Juniper & Rye teardown

A full invented run. Juniper & Rye is a made-up home-baking YouTube creator; Crumbline Academy is a made-up competitor. All URLs point to example domains or placeholder ids.

## Inputs
| File | What it is |
|---|---|
| `raw-export.json` | 24 posts in yt-dlp-style fields, as a scraper or `yt-dlp --dump-json` would give |
| `transcripts/*.txt` | Packed transcripts of three outliers |
| `comments.json` | 24 comments from the top Short |
| `trend-items.csv` | 11 items collected for a 30-day scan |
| `evidence-pack.md`, `evidence-pack-2026-10.md` | Competitor pack this month and last month |

## Commands (run from this folder)
```bash
S=../../skills
python3 $S/creator-teardown/scripts/fetch_posts.py --provider file raw-export.json -o posts.json
python3 $S/creator-teardown/scripts/profile_stats.py posts.json --today 2026-11-20 > profile-stats.md
python3 $S/outlier-finder/scripts/outliers.py posts.json > outliers.md
python3 $S/transcript-intel/scripts/hooks.py transcripts/*.txt > hooks-transcripts.md
python3 $S/transcript-intel/scripts/hooks.py --posts posts.json > hooks-titles.md
python3 $S/comment-mining/scripts/mine_comments.py comments.json --top 4 --bank quote-bank.yaml \
  --source-url https://www.youtube.com/shorts/jrS05example --source-type comment > comments.md
python3 $S/trend-scan/scripts/trend_score.py trend-items.csv --today 2026-11-20 > trends.md
python3 $S/competitor-research/scripts/evidence_check.py evidence-pack.md --baseline evidence-pack-2026-10.md > evidence-check.txt
```

## Outputs
`posts.json`, `profile-stats.md`, `outliers.md`, `hooks-transcripts.md`, `hooks-titles.md`, `comments.md`, `trends.md`, `evidence-check.txt`, `quote-bank.yaml` (the bank appends, so delete it before a rerun), and the written report `teardown.md`.
