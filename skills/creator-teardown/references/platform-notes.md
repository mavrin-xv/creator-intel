# Platform notes

| Platform | URL form | Rank "top" by | Notes |
|---|---|---|---|
| YouTube long | `youtube.com/@name/videos` | views | Score Shorts and long-form separately |
| YouTube Shorts | `youtube.com/@name/shorts` | views | The fetcher marks everything from this tab as `short` |
| TikTok | `tiktok.com/@name` | views | yt-dlp works without login for most public profiles |
| Instagram | `instagram.com/name/` | comments | Reach is hidden; comments show intent. Profiles often need cookies |
| X | `x.com/name` | likes and reposts | yt-dlp only sees posts with video; use a scraper export for text posts |

## Carousels
yt-dlp returns a carousel as `_type: playlist` with `entries`; the fetcher marks it `carousel`. For slide images, instaloader (MIT) downloads them: `instaloader -- -SHORTCODE`. Read the slides as images; the first slide is the hook.

## X content types
Hot take (one line, a claim), thread (hook post, numbered body, closing CTA), article (long-form post), single tweet with media. For threads, the hook post plus the second post decide whether anyone opens it; treat them as the hook.

## Rate limits and manners
Fetch at most a few hundred posts per run. Add `--sleep-requests 1` to yt-dlp if you see HTTP 429. Do not fetch private accounts.
