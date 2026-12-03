![creator-intel](assets/banner.png)

# creator-intel

**Drop a creator's handle or URL and get a teardown: metrics, outlier posts, transcripts, hooks, CTA, audience language and what to copy, plus 30-day trend scans and sourced competitor packs.**

Scrolling a competitor's feed for an hour gives you a feeling, not a reason their posts work.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20any%20SKILL.md%20agent-black)
![Python](https://img.shields.io/badge/helpers-Python%203.8%2B-green)
![Data](https://img.shields.io/badge/data-yt--dlp%20%2B%20Whisper%2C%20no%20keys-orange)

```bash
git clone https://github.com/mavrin-xv/creator-intel && cd creator-intel
pip install yt-dlp faster-whisper       # free data path; ffmpeg must be on PATH
./install.sh                            # or: ./install.sh --project
```

<!-- install-notes:start -->
Other ways in: as a Claude Code plugin, run `/plugin marketplace add mavrin-xv/creator-intel` and then `/plugin install creator-intel@creator-intel`. For Codex or another agent that reads `SKILL.md`, copy the folders under `skills/` into its skills directory (for Codex, `~/.codex/skills`) and copy `templates/` into each copied skill folder, as `install.sh` does: `for s in skills/*/; do cp -R "$s" ~/.codex/skills/; cp -R templates ~/.codex/skills/$(basename "$s")/; done`. Slash commands are Claude Code only; elsewhere, say the phrases in the "Say" column below. On Windows, run `install.sh` from Git Bash or WSL and type `py -3` where these docs say `python3`.
<!-- install-notes:end -->

Then in Claude Code: `/teardown https://www.youtube.com/@somecreator/shorts`

## For agents: start here

Needs Python 3.8+. The free data path also needs `yt-dlp`, `ffmpeg` and `faster-whisper` (or `openai-whisper`); no accounts or keys. Without network or yt-dlp, use a saved export with `--provider file`.

1. Install (above) and keep the clone: `docs/` and `examples/` are not copied into the skills folder. Paths in a `SKILL.md` are relative to that skill's folder, so call scripts by full path, for example `python3 ~/.claude/skills/creator-teardown/scripts/fetch_posts.py`.
2. Prove it works offline: from `examples/juniper-rye-teardown`, run the commands in [AGENTS.md](AGENTS.md); all exit 0 and `evidence_check.py` prints PASS.
3. Read `skills/creator-teardown/SKILL.md` first. It calls `outlier-finder`, `transcript-intel` and `comment-mining` in order. `trend-scan` and `competitor-research` are separate jobs.
4. Ask the owner: the handle or URL and platform, their own niche and offer (so "what to copy" is theirs), and whether they have a scraper export or need yt-dlp. For Instagram, ask for `--cookies <browser>` or an export.
5. Fill the slots for their niche, not the shipped baking example: `templates/hook-canon.md` (copy to `work/`) and, for their own hook rules, comment buckets or trend weights, a copy of `templates/creator-intel.example.json` passed with `--config`. [docs/build-your-own-canon.md](docs/build-your-own-canon.md) has a recipe and a test for each.

---

## What it solves

| Pain | What the pack does |
|---|---|
| Top posts by raw views just show the channel's size | Outlier score: each post against the median of the 9 posts before it, Shorts and long-form apart |
| Watching 30 videos to find the hook pattern | Local transcripts with timestamps, hooks cut from the first 3 seconds and labelled by type |
| "They grow because they're good" | Five-dimension teardown: snapshot, engagement, hooks, structure, strategy, with evidence on each line |
| Missing the comment-to-get-it funnel | Flags posts where comments run above 1.5x likes and finds the trigger word |
| Guessing what the audience wants | Comment buckets (requests, questions, objections, pains) and a verbatim quote bank |
| One viral post mistaken for a trend | 30-day scan scored within each source, with extra weight only when 3 or more sources agree |
| Competitor decks full of opinions | Evidence pack where every bullet has a URL, a quote or an UNVERIFIED tag, checked by a script and diffed month to month |
| Paying for a scraper before knowing you need one | yt-dlp and Whisper by default; any scraper API plugs in through an env var |

## What's inside

| Skill | What it does | Say |
|---|---|---|
| `creator-teardown` | Entry point: fetch, snapshot, outliers, transcripts, comments, money path, report | "analyze @handle", "tear down this creator", "what's their strategy" |
| `outlier-finder` | Posts that beat the creator's own baseline, the patterns they share, packaging ideas | "which videos overperformed", "find their outliers", "proven video ideas" |
| `transcript-intel` | Local transcript, hook type, body structure, claims and CTA with timestamps | "transcribe this", "break down this hook", "why does this video work" |
| `comment-mining` | Comment buckets, repeated phrases, comment-gate word, quote bank | "mine the comments", "what does the audience want" |
| `trend-scan` | 30-day multi-source scan, grouped into trends, ranked by impact x confidence | "what's trending in X", "last 30 days in X" |
| `competitor-research` | Sourced evidence pack: positioning, offer, ads, reviews, gaps; watch mode | "research my competitor", "find gaps", "watch this competitor" |

Slash commands: `/teardown`, `/outliers`, `/transcribe`, `/comments`, `/trends`, `/competitor`.

## Quick start

```bash
S=skills
python3 $S/creator-teardown/scripts/fetch_posts.py https://www.youtube.com/@somecreator/shorts --limit 30 -o posts.json
python3 $S/creator-teardown/scripts/profile_stats.py posts.json
python3 $S/outlier-finder/scripts/outliers.py posts.json
python3 $S/transcript-intel/scripts/transcribe.py https://www.youtube.com/shorts/VIDEO_ID --model base -o work/v1
python3 $S/transcript-intel/scripts/hooks.py work/v1.txt
```

Example prompt: `/teardown @juniperandrye on YouTube, I teach gluten-free baking`

Sample output, from the invented run in [examples/juniper-rye-teardown](examples/juniper-rye-teardown/teardown.md):

```
OUTLIERS  5.0x BREAKOUT  short  "Nobody tells you about steam"
          4.75x outlier  long   "I baked the same loaf 10 ways so you don't have to"
HOOK      "Nobody tells you this about steam. Your oven dumps it in the first
          ninety seconds."  [provocation]
CTA       spoken at 19.3 s: "Comment LOAF and I'll send it."  (comment-gate, free PDF)
COMMENTS  top question: "Where do you even buy lava rocks?" (412 likes, no video yet)
COPY      "nobody tells you" + side by side in the first frame
```

## How it works

```
 handle / URL
      |
      v
 fetch_posts.py ---- provider: ytdlp (default) | file (any export) | http (your API)
      |
      v  posts.json (one schema for every platform)
      |
      +--> profile_stats.py ...... cadence, medians, engagement, comment-gate flags
      +--> outliers.py ........... score vs previous 9 in the lane -> which posts to study
                 |
                 v
          transcribe.py (yt-dlp + ffmpeg + Whisper, local) -> hooks.py
          yt-dlp --write-comments -> mine_comments.py -> quote-bank.yaml
                 |
                 v
          teardown report (templates/teardown.md)

 trend items CSV  -> trend_score.py   -> ranked trends
 evidence pack.md -> evidence_check.py -> PASS / FAIL + diff vs last month
```

Scripts do the counting and scoring. The agent reads the posts and transcripts and writes the judgement.

## Make it yours

The hook types, title skeletons, structure patterns, comment buckets and trend weights in this pack are a shipped example. The pack studies other creators; your own canon is one file you fill from 3 to 5 reference creators plus your own account (`templates/hook-canon.md`). Rule tables and weights live in a JSON config (`templates/creator-intel.example.json`) that `hooks.py`, `outliers.py`, `mine_comments.py` and `trend_score.py` read with `--config`. Recipes and a held-out test for each: [docs/build-your-own-canon.md](docs/build-your-own-canon.md).

## Configure

| Variable | Used by | What it does |
|---|---|---|
| `CI_HTTP_URL` | `fetch_posts.py --provider http` | Your scraper endpoint, with `{handle}` and `{limit}` placeholders |
| `CI_HTTP_HEADERS` | same | JSON headers, for example your API key |
| `WHISPER_DEVICE` | `transcribe.py` | `cpu` (default) or `cuda` |
| `YOUTUBE_API_KEY` | optional, by hand | YouTube Data API for large channel histories |

`--config <file>` on `hooks.py`, `outliers.py`, `mine_comments.py` and `trend_score.py` replaces the built-in rule tables, cut-offs and weights. Without it the scripts use their built-in defaults.

Instagram profiles usually need `--cookies <browser>` (your own logged-in browser) or an export from a scraper with `--provider file`. Details: [data sources](skills/creator-teardown/references/data-sources.md).

## Honest limits

- Hook and comment labels are regex first passes, in English. The agent corrects them by reading; other languages need hand bucketing.
- Public data has no watch time, retention or conversion. The teardown lists these as open questions instead of guessing.
- yt-dlp extractors break when platforms change. Update it often (`pip install -U yt-dlp`).
- Whisper can invent words over music or silence. Lines without a visible speaker are worth a check.
- Trend grouping by shared title words is rough. Read the groups.
- Tested live on public YouTube Shorts (fetch, transcripts, comments). Instagram, TikTok and the http provider are tested only on saved exports.

## Credits

- Skill set shape (outliers, transcript intelligence, comment mining, teardown) inspired by https://github.com/ScrapeCreators/social-media-research-skills (MIT). No code copied.
- 30-day multi-source scan and "several sources agree ranks highest" inspired by https://github.com/mvanhorn/last30days-skill (MIT, Matt Van Horn). Not bundled; install it for its collectors.
- Evidence rule (a URL, a quote or an explicit tag on every claim) adapted from https://github.com/boringmarketer/boring-marketing-skills (MIT).
- Packed transcript lines that break on pauses adapted from https://github.com/moritzkremb/claude-eyes (MIT).
- Word-timestamp transcript handling also informed by https://github.com/browser-use/video-use (MIT).
- Outlier score definition follows the public explanation at https://support.vidiq.com/en/articles/9660010-outliers.
- Runs on https://github.com/yt-dlp/yt-dlp (Unlicense).
- Transcribes with https://github.com/SYSTRAN/faster-whisper (MIT).
- Or with https://github.com/openai/whisper (MIT).
- Carousel slides via https://github.com/instaloader/instaloader (MIT).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run the commands in [AGENTS.md](AGENTS.md) before a pull request.

<!-- author:start -->
## Author

Built and maintained by [Artem Mavrin](https://github.com/mavrin-xv). This repo is one of a set of agent skill packs for marketing and operations work. Each one installs on its own; the full list is in [agent-skill-packs](https://github.com/mavrin-xv/agent-skill-packs). If a pack saved you an afternoon, a star helps other people find it.
<!-- author:end -->

## License

MIT. See [LICENSE](LICENSE).
