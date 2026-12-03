# AGENTS.md

Notes for coding agents (Claude Code, Codex, Cursor, others) working on this repository.

## What this is

A skill pack. The product is the text in `skills/*/SKILL.md` and `references/`, plus Python helpers in `skills/*/scripts/`. All scripts use the standard library; the free data path calls the external tools yt-dlp, ffmpeg and Whisper.

## Layout

- `skills/creator-teardown/`: the entry point. Owns `fetch_posts.py` (providers and the post schema) and `profile_stats.py`. Change the schema here first; every other script reads `posts.json`.
- `skills/outlier-finder/`, `skills/transcript-intel/`, `skills/comment-mining/`, `skills/trend-scan/`, `skills/competitor-research/`: one job each, one or two scripts each.
- `templates/`: blank report, evidence pack, quote bank, trend CSV, hook canon and the example config (`creator-intel.example.json`, the defaults of `hooks.py`, `outliers.py`, `mine_comments.py` and `trend_score.py`; keep it equal to the constants in those scripts). The installer copies them into the skills that use them.
- `examples/juniper-rye-teardown/`: a full invented run with every input and output.
- `commands/`: thin slash commands that call a skill.

## Rules

- SKILL.md frontmatter has only `name` (same as the folder) and `description` (under 1024 characters, says what and "Use when"). Bodies under 500 lines; detail goes to `references/`.
- Scripts: Python 3.8+, `--help` works, output in UTF-8, exit codes in the docstring. No API keys in code; read them from environment variables.
- Never add a paid API as a default. New providers go behind `--provider`.
- Rule tables, word lists and weights are slots: built-in defaults stay in the script, `--config` overrides them, and a run without `--config` must print what it printed before. Method for users: `docs/build-your-own-canon.md`.
- Examples use invented creators and businesses with example URLs.
- Run before you finish (from `examples/juniper-rye-teardown`; outputs should match the committed files):

```bash
S=../../skills
python3 $S/creator-teardown/scripts/fetch_posts.py --provider file raw-export.json -o posts.json
python3 $S/creator-teardown/scripts/profile_stats.py posts.json --today 2026-11-20
python3 $S/outlier-finder/scripts/outliers.py posts.json
python3 $S/transcript-intel/scripts/hooks.py transcripts/*.txt
python3 $S/comment-mining/scripts/mine_comments.py comments.json --top 4
python3 $S/trend-scan/scripts/trend_score.py trend-items.csv --today 2026-11-20
python3 $S/competitor-research/scripts/evidence_check.py evidence-pack.md --baseline evidence-pack-2026-10.md
```

Expected exit codes: all 0. `evidence_check.py` prints PASS.
