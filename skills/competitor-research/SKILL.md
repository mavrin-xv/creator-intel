---
name: competitor-research
description: Builds an evidence pack on a competitor (a creator, a course, a product or a local business) covering positioning, offer and pricing, ads, reviews and audience language, and the gaps you can take, where every bullet carries a URL, a verbatim quote or an UNVERIFIED tag, then checks the pack with a script and diffs it against last month's pack. Use when the user asks "research my competitor", "competitive analysis", "what is X selling", "how are they positioned", "compare us to them", "find gaps in the market", "what do their customers complain about", "watch this competitor", or names a rival brand or account.
---

# Competitor research

Most competitor research is opinion with a logo on it. This skill only keeps what can be checked.

## Inputs

- One to five competitors: name plus a website or profile URL.
- The user's own offer and audience, so gaps are relevant.
- Optional: last month's pack for watch mode.

## Procedure

1. **Copy the template** `templates/evidence-pack.md` (repo root) to `work/<competitor>-YYYY-MM.md`.
2. **Positioning.** From the homepage, bio and About page: the one-line promise, who it is for, the enemy they name, proof they show. Quote them.
3. **Offer.** Products, prices, guarantees, the lead magnet and the path from free to paid. Prices only with a URL and the date you saw them.
4. **Ads.** Search the public ad libraries (Meta Ad Library, Google Ads Transparency Center, TikTok Creative Center) for the brand. Record each ad's hook, offer and start date. Rules for reading them: [references/reading-evidence.md](references/reading-evidence.md).
5. **Content.** Run `creator-teardown` on their main account if they have one, and copy the outliers and hooks here.
6. **Reviews and audience.** Collect verbatim quotes from reviews, Reddit, forums and comments (`comment-mining` does the comments). Put them in the quote bank. Aim for 25 or more quotes from 3 or more source types.
7. **Gaps.** Write the three gaps from [references/reading-evidence.md](references/reading-evidence.md): an unserved segment, an unanswered objection, a missing format or channel. Each gap cites at least two pieces of evidence.
8. **Check.** `python3 scripts/evidence_check.py work/<competitor>-YYYY-MM.md` fails the pack if a bullet has no URL, quote or tag, if a required section is empty, or if the quote bank is too thin. Fix until it passes. Standard: [references/evidence-standard.md](references/evidence-standard.md).
9. **Watch mode.** Next month, `--baseline` last month's pack. The script lists bullets that appeared and disappeared; read those first.

## Hard rules

- No claim without a source. "They probably" is an UNVERIFIED tag, not a bullet.
- Paid claims (ads, sales pages) outrank homepage claims: money shows what they really sell.
- Never pretend to be a customer, never sign up with fake details, never message their staff.
- Public pages only. No scraping behind logins.

## Output

The filled evidence pack, then a one-screen summary: their promise, their best-selling offer, their longest-running ad, the top 3 complaints with counts, the three gaps, and 3 moves for the user.
