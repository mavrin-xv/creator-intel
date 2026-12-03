# Comment buckets

> Shipped example. Replace with your own: see docs/build-your-own-canon.md in the pack repo.
> `mine_comments.py` reads its buckets from the `comments` section of a config JSON when you pass `--config` (defaults: `templates/creator-intel.example.json`). That JSON is the slot; this table describes the shipped rules.

| Bucket | Catches | Use it for |
|---|---|---|
| cta_reply | a single ALL-CAPS word or a word the creator asked for ("LOAF", "guide", "send it") | Finding the comment-gate word and how many people want the lead magnet |
| request | "can you do", "please make", "part 2", "do one on" | The next video, with demand already proven |
| question | ends with "?", or starts with how/what/why/does/is/can | FAQ content, gaps in the video |
| objection | "but", "doesn't work", "too expensive", "not for", "scam", "I tried" | Lines for the offer, the next video's "but what about" |
| pain | "I struggle", "every time", "always", "can't", "hate when", "my X keeps" | Hook and headline wording in the audience's own words |
| praise | "thank you", "finally", "this helped", "saved" | Proof the angle lands; testimonials only with permission |
| other | the rest | Skim for anything the rules missed |

Order matters: "Can you do one on rye?" is a request, not a question, because request is checked first.

## Limits
- The rules are English. For other languages, read the comments and bucket by hand, or put your own patterns in `comments.buckets` of the config JSON and pass it with `--config`.
- Sarcasm lands in praise. Bots and giveaways land in cta_reply. Read the top of each bucket.
- yt-dlp sorts by "top" by default; recent-first misses the comments that shaped the video's reach.

## Repeated phrases
The script counts 3-word phrases that appear in 3 or more comments. These are the audience's stock phrases: "every single time", "comes out flat". They make strong hooks.
