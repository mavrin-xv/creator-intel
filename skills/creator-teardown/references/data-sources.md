# Data sources

The pack runs on free tools by default. Paid scrapers are optional and plug in without code changes.

| Need | Free path | Optional paid path |
|---|---|---|
| Post list and counts | yt-dlp (`fetch_posts.py`, default provider) | any scraper API through `--provider http`, or its export through `--provider file` |
| Audio and transcript | yt-dlp + ffmpeg + faster-whisper or openai-whisper, all local | a hosted speech-to-text API; save its word timestamps as JSON and run `transcribe.py --from-json` |
| Comments | `yt-dlp --write-comments --skip-download` | scraper export; `mine_comments.py` reads common field names |
| Carousel slides | instaloader | scraper export with image URLs |
| YouTube channel history | yt-dlp | YouTube Data API v3 with your own key in `YOUTUBE_API_KEY` (free quota) |

## The http provider
```bash
export CI_HTTP_URL='https://api.example-scraper.com/v1/tiktok/profile/videos?handle={handle}&limit={limit}'
export CI_HTTP_HEADERS='{"x-api-key": "YOUR_KEY"}'
python3 fetch_posts.py --provider http somecreator --limit 30 -o posts.json
```
The response can be a list, or an object with `items`, `data`, `videos`, `posts`, `entries` or `results`. Field names are mapped through the alias table at the top of `fetch_posts.py`; add a line there if your provider uses a new name.

Keys live in environment variables only. Never write them into posts.json, reports or this repo.

## Installing the free tools
```bash
pip install yt-dlp faster-whisper      # or openai-whisper
# ffmpeg: winget install ffmpeg | brew install ffmpeg | apt install ffmpeg
pip install instaloader                # only for carousel slides
```
