---
name: transcript-intel
description: Transcribes any video or audio (YouTube, TikTok, Instagram Reels, X, 1000+ sites, or a local file) with local yt-dlp and Whisper into a packed, timestamped transcript, then cuts out the hook, labels its type, maps the body structure, and pulls claims, quotes and the CTA. Use when the user says "transcribe this", "what does this video say", "get the script of this reel", "break down this hook", "why does this video work", "extract the structure", or sends a media URL to study.
---

# Transcript intel

## Inputs

- One or more URLs or local files.
- Optional: language code (default auto-detect) and a jargon list for spelling (names, products, niche terms).

## Procedure

1. **Transcribe.** `python3 scripts/transcribe.py <url or file> --model small -o work/<id>`.
   - Writes `<id>.txt` (packed lines, a new line on every pause of 0.5 s or more) and `<id>.json` (word timestamps). Format: [references/transcript-format.md](references/transcript-format.md).
   - Use `--prompt "levain, banneton, Juniper & Rye"` for jargon. Use `--model base` when only hooks matter, `medium` or larger for accents and noisy audio.
   - No Whisper installed, or the user already has a transcript with word timings: `--from-json`.
2. **Hooks.** `python3 scripts/hooks.py work/*.txt` takes everything said in the first 3 seconds and labels it. `--posts posts.json` does the same for titles and captions. The labels are a first pass; correct them by reading. Types and formulas: [references/hook-types.md](references/hook-types.md).
   - The hook types, formulas and structure patterns are a shipped example. With your own rule table, add `--config work/creator-intel.json` (defaults in `templates/creator-intel.example.json`, repo root). To build your own, see `docs/build-your-own-canon.md` in the pack repo.
3. **Structure.** Read the whole transcript and name the body pattern (list, story arc, hot take, myth busting, before and after, how-to, case study, comparison) with [references/structure-patterns.md](references/structure-patterns.md). Mark with timestamps: hook end, setup, payoff, re-hooks, CTA.
4. **Atoms.** Pull out: claims (with timestamps), numbers, verbatim quotable lines, the CTA wording, and any lead magnet named.
5. **Why it works.** One paragraph per video: what the hook promises, when the promise is paid, what keeps a viewer past second 10.

## Hard rules

- Quote verbatim. A transcript error stays, marked `[sic]`, rather than being silently fixed.
- Keep timestamps on every claim and quote so anyone can check them.
- Whisper can invent words in silence or music. If a line has no matching audio, drop it.
- Transcripts of other people's videos are for study. Do not republish them.

## Output

```
VIDEO:      url, duration, language
HOOK:       "verbatim" [type] (0.0-2.9 s)
STRUCTURE:  pattern; hook 0-3 s, setup 3-9 s, payoff 9-14 s, CTA 19-22 s
CLAIMS:     [005.70] "..."
CTA:        "verbatim" (spoken / on screen / caption)
WHY:        one paragraph
```
