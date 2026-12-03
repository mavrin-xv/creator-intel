# Build your own canon: creator-intel

This pack studies other creators. Out of the box it also carries opinions: a table of hook types with regex rules, ten title skeletons, eight body structures, six comment buckets and a set of trend weights. They are a shipped example from a general creator niche in English. Keep the scripts and the step order. Replace the lists and numbers with ones drawn from your niche and your own account, and write the result into one file you own: the hook canon.

## What is baked in

| File | What it holds | Slot that overrides it |
|---|---|---|
| `skills/transcript-intel/references/hook-types.md` | Hook types, ten formulas, traits to count | `templates/hook-canon.md` (your copy), section Hooks |
| `skills/transcript-intel/scripts/hooks.py` `RULES` | Regex per hook type, 3 second hook window | `hooks.rules` and `hooks.seconds` in the config JSON |
| `skills/outlier-finder/references/packaging-skeletons.md` | Title skeletons, first frame and first line rules | `templates/hook-canon.md`, section Title skeletons |
| `skills/transcript-intel/references/structure-patterns.md` | Eight body patterns and timing marks | `templates/hook-canon.md`, section Structures |
| `skills/outlier-finder/references/outlier-method.md` and `outliers.py` `DEFAULTS` | Band cut-offs (5x, 2x, 0.5x), baseline window | `outliers.*` in the config JSON |
| `skills/comment-mining/references/buckets.md` and `mine_comments.py` `BUCKETS` | Bucket names, order, English patterns, quote bank limits | `comments.*` in the config JSON |
| `skills/trend-scan/references/scoring.md` and `trend_score.py` `DEFAULTS` | Freshness floor, source bonus and penalty, bands, stop words | `trends.*` in the config JSON |

The config JSON is one file for all four scripts. Copy `templates/creator-intel.example.json` to `work/creator-intel.json`, edit the copy and pass it with `--config work/creator-intel.json`. A flag on the command line beats the config, the config beats the built-in default, and a run without `--config` behaves as before. Each script reads only its own section and ignores keys it does not know.

The outlier cut-offs rarely need a change. If almost every post on a small account lands in `normal`, lower `outliers.outlier`; if a spiky account marks a third of its posts, raise it. The band names stay fixed. `--window` and `--min-baseline` on the command line beat `outliers.window` and `outliers.min_baseline`.

Not in the config: the title stop words (`STOP` in `outliers.py`), the comment-gate ratio of 1.5 (`profile_stats.py`) and the "you" and first-person checks in `hooks.py` `traits()`. Edit those in the script.

## Recipe 1. Hooks and title skeletons: 3 to 5 reference creators plus your own account

Inputs: 3 to 5 creators in your niche and your own account, about 30 posts each in the lane you publish in. One of the reference creators is held out: fetch it, do not read it until the test.

1. Fetch every account, yours included:
   `python3 skills/creator-teardown/scripts/fetch_posts.py <url> --limit 30 -o work/<name>-posts.json`
2. Score each file: `python3 skills/outlier-finder/scripts/outliers.py work/<name>-posts.json --csv work/<name>-outliers.csv`. The outliers are your good samples, the flops are your bad ones.
3. Label the titles: `python3 skills/transcript-intel/scripts/hooks.py --posts work/<name>-posts.json --json > work/<name>-hooks.json`.
4. Transcribe the top 3 outliers per creator and cut the spoken hooks:
   `python3 skills/transcript-intel/scripts/transcribe.py <url> --model base -o work/<id>`, then `python3 skills/transcript-intel/scripts/hooks.py work/*.txt`.
5. For each outlier, strip the topic and keep the shape, for example "count, then the cost of the mistake". Group the shapes.
6. Keep a shape when it shows up in 3 or more outliers across at least 2 creators and is rare among the flops. Mark the shapes that already scored as an outlier on your own account, and the ones that flopped for you.
7. Copy `templates/hook-canon.md` to `work/hook-canon.md`. Write one line per shape: the shape, one example in your niche in your words, the post URLs it came from and their scores. Do the same for title skeletons, using the openers and lift words that `outliers.py` prints.
8. Turn the shapes a regex can see into rules. In `work/creator-intel.json`, replace `hooks.rules` with your own `{"name", "pattern"}` entries. Patterns run on the lowercased hook. Keep a rule named `number` if you want the "a number in N of M" line to keep working.

Test: run steps 2 and 3 on the held-out creator with `--config work/creator-intel.json`. Your labels should be more common among its outliers than among its flops. If `statement` (no label) covers more than half of the outliers, the table misses a shape. Read those posts and add it.

## Recipe 2. Structures: from transcripts

Inputs: transcripts of 10 outliers and 5 flops from the same set of accounts, 2 outliers held out.

1. Transcribe with `transcribe.py` as above. Read each `.txt` in full.
2. Outline each one with timestamps: hook end, setup, payoff, re-hook, CTA.
3. Name the body pattern in your own words. Write down what the outlier outlines share and the flop outlines lack, with seconds: where the payoff lands, how many re-hooks, where the CTA sits.
4. Write the patterns into the Structures section of `work/hook-canon.md` as ranges, for example "payoff between second 5 and 9, one re-hook before the middle".

Test: outline the two held-out outliers without looking at the canon, then check them against it. If a real outlier does not fit any pattern, the ranges are too tight.

## Recipe 3. Comment buckets: from your own audience

Inputs: about 200 comments from your own posts or from the closest reference creator, 40 of them set aside and bucketed by hand.

1. Run the shipped rules: `python3 skills/comment-mining/scripts/mine_comments.py work/c.info.json --top 8`.
2. Read the `other` bucket and the top of every bucket. Note the phrases your audience uses to ask, object and complain that the patterns missed, and any bucket your niche needs (for example "where to buy").
3. Edit `comments.buckets` in `work/creator-intel.json`. Order matters: the first match wins. For another language, replace the patterns. Set `"case_sensitive": true` on a bucket that must see capitals, as the gate word bucket does. Keep the name `cta_reply` for that bucket: the script lists its words under "Comment-gate words" in place of top comments.
4. Set `comments.bank_buckets` to the buckets you want saved by `--bank`.

Test: run the script with `--config` on the 40 hand-bucketed comments and compare. Fix the buckets where the script and your hand labels disagree more than a few times.

## Recipe 4. Trend weights: from scans you already acted on

Inputs: 2 or 3 past scans (the CSV files) and about ten trends from them with a known outcome: you made the piece and it beat your baseline, or it did not. Keep the latest scan out.

1. Rerun each scan: `python3 skills/trend-scan/scripts/trend_score.py work/trend-items.csv --today <scan date>`.
2. Mark which band each known trend fell into. Trends that paid off should sit in the top two bands.
3. If single-source trends paid off in your niche, lower `trends.single_source_penalty`. If your niche moves in days, shorten `trends.days` and lower `trends.fresh_floor`. Move the `trends.bands` floors until the top band holds mostly trends that paid off.
4. Add niche filler words to `trends.stop_words` when unrelated items group together. This key replaces the whole list, so keep the shipped words in it.

Test: score the held-out scan with `--config` and check the bands against what happened.

## When to recalibrate

- After about ten of your own posts made from the canon: promote shapes that scored as outliers, drop the ones that flopped twice.
- When a new reference creator starts beating the others, add it and rerun recipe 1.
- When `other` grows past a third of the comments, rerun recipe 3.
- Once a quarter for trend weights.

Date `work/hook-canon.md` and `work/creator-intel.json` and name the posts and the window they came from.

Shared method for all packs: https://github.com/mavrin-xv/agent-skill-packs/blob/main/docs/build-your-own-canon.md
