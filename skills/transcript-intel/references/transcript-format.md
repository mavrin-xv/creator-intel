# Transcript format

## Packed lines
```
[000.00-001.84] Nobody tells you this about steam.
[002.40-005.10] Your oven dumps it in the first ninety seconds.
```
Each line is a phrase: words joined until a pause of 0.5 s or more, or 14 words. The start and end times come from Whisper word timestamps.

Why this shape: an agent can read a whole video at a glance, find any moment by time, and see pacing. Long gaps between lines show pauses, cuts or visual-only beats. Short dense lines show fast talk.

## Word JSON
```json
{"language": "en", "words": [{"word": " Nobody", "start": 0.0, "end": 0.42}, ...]}
```
`transcribe.py --from-json` accepts this shape or the raw Whisper output (`segments` with `words`). Use it to repack with a different `--gap`, or to bring in a transcript from a hosted speech-to-text service.

## Accuracy notes
- Auto language detection reads the first 30 seconds. For mixed-language videos, force `--language`.
- `--prompt` (Whisper initial prompt) fixes spelling of names and jargon; keep it under 200 characters.
- Music-only stretches can produce invented lines. Check any line where the video shows no speaker.

Credit: the packed-line format and 0.5 s gap rule are adapted from claude-eyes (MIT) and video-use (MIT); see the README credits.
