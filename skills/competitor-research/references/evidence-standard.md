# Evidence standard

Every bullet in a pack is one of:

| Kind | Looks like | Counts as |
|---|---|---|
| Sourced | `- Promise: "Bake your first loaf in a weekend" (https://example.com/)` | evidence |
| Quote | `- "the course skips shaping entirely" (review, https://example.com/r/1)` | evidence |
| UNVERIFIED | `- UNVERIFIED: they seem to run a summer sale` | a lead to check, not a finding |
| NOT FOUND | `- NOT FOUND: no public pricing page` | a finding (absence is information) |

## Required sections
Positioning, Offer, Ads, Reviews, Gaps. `evidence_check.py` fails the pack if any is missing or has no sourced bullet.

## Quote bank minimum
25 quotes from 3 or more source types (review, reddit, comment, forum, survey). Below that, patterns in complaints are guesses. Change with `--min-quotes` and `--min-types` when the niche is small, and say so in the summary.

## Dates
Write the date you saw a price, an ad or a page. Competitors change both often.

Credit: the "every claim needs a source or an explicit tag" rule is adapted from boring-marketing-skills (MIT): https://github.com/boringmarketer/boring-marketing-skills.
