---
name: comment-mining
description: Pulls comments from a video or post (yt-dlp for YouTube, TikTok and others, or any scraper export) and sorts them into buckets (comment-gate replies, requests, questions, objections, pains, praise), counts repeated phrases, and saves verbatim audience language to a quote bank. Use when the user asks "what are people saying in the comments", "mine the comments", "what does the audience want", "find content ideas from comments", "what's the comment-to-get word", "voice of customer from comments", or wants real audience wording for hooks and offers.
---

# Comment mining

Comments are the cheapest voice-of-customer data there is. The buckets show what to make next (requests, questions), what to answer in copy (objections), and which words the audience uses for their own problem (pains).

## Inputs

- A video URL, or a comments file: yt-dlp `.info.json`, any JSON export with comment objects, or a plain text file with one comment per line.
- Optional: the source URL and type for the quote bank (`comment`, `review`, `reddit`, `forum`).

## Procedure

1. **Fetch** (skip if the user gave a file):
   ```bash
   yt-dlp --skip-download --write-comments --write-info-json \
     --extractor-args "youtube:max_comments=300,all,all,all" -o "work/c" <url>
   ```
   This writes `work/c.info.json`. TikTok and some other sites also return comments; Instagram usually needs a scraper export.
2. **Sort.** `python3 scripts/mine_comments.py work/c.info.json --top 8 --bank work/quote-bank.yaml --source-url <url> --source-type comment`.
   Buckets are checked in this order, and a comment lands in the first match: cta_reply, request, question, objection, pain, praise, other. Rules and limits: [references/buckets.md](references/buckets.md).
   The shipped buckets are an English example. With your own, add `--config work/creator-intel.json` (defaults in `templates/creator-intel.example.json`, repo root); see `docs/build-your-own-canon.md` in the pack repo.
3. **Read the top of each bucket** (the script sorts by likes). Fix wrong buckets by hand; regex misses sarcasm and other languages.
4. **Name the comment-gate word** if cta_reply is large: it is the creator's lead magnet trigger. Check the caption or pinned comment for what it gives.
5. **Turn into actions:**
   - Requests and repeated questions become content ideas, with the count ("asked 7 times").
   - Objections become lines for the offer page or the next video.
   - Pains, verbatim, become hook and headline wording.
6. **Save** the best 10 to 25 quotes in the bank ([references/quote-bank.md](references/quote-bank.md)). The bank is shared with `competitor-research`.

## Hard rules

- Quote verbatim, typos and all. Do not merge two comments into one quote.
- Keep the source URL on every quote.
- Drop usernames from anything that leaves your machine. The script never stores them.
- A bucket with fewer than 3 comments is a hint, not a finding.

## Output

```
BUCKETS:    counts per bucket, with the top 3 verbatim each
REPEATS:    phrases said 3+ times
GATE WORD:  WORD (n replies) -> what it gives, or "none"
IDEAS:      requests and questions as content ideas with counts
COPY:       objections to answer, pains to use as hooks
```
