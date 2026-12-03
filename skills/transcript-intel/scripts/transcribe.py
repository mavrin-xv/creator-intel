#!/usr/bin/env python3
"""Transcribe a video URL or file into a packed, timestamped transcript.

Steps: yt-dlp pulls audio only (wav, 16 kHz mono via ffmpeg) -> a local Whisper
model transcribes with word timestamps -> words are packed into phrase lines,
breaking on any silence of 0.5 s or more:

  [002.52-005.36] so the first thing nobody tells you
  [005.90-009.10] is that the oven matters less than the flour

Engines (auto-detected in this order, or pick with --engine):
  faster-whisper  pip install faster-whisper   (fastest on CPU)
  whisper         pip install openai-whisper
  none            skip transcription; use --from-json to pack an existing
                  Whisper-style JSON (segments with "words": [{word,start,end}])

Usage:
  python transcribe.py https://www.youtube.com/shorts/XXXX --model small -o talk
  python transcribe.py clip.mp4 --language en --prompt "sourdough, levain, banneton"
  python transcribe.py --from-json words.json -o talk
Writes talk.txt (packed), talk.json (words). Env WHISPER_DEVICE=cuda to use a GPU (default cpu). Needs ffmpeg on PATH for URLs and video files.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

GAP = 0.5


def fetch_audio(src, workdir):
    if os.path.exists(src) and src.lower().endswith(".wav"):
        return src
    out = os.path.join(workdir, "audio.wav")
    if os.path.exists(src):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", out]
    else:
        exe = shutil.which("yt-dlp")
        base = [exe] if exe else [sys.executable, "-m", "yt_dlp"]
        cmd = base + ["-x", "--audio-format", "wav", "--no-playlist", "--no-warnings",
                      "--postprocessor-args", "ffmpeg:-ac 1 -ar 16000",
                      "-o", os.path.join(workdir, "audio.%(ext)s"), src]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        sys.exit("audio extraction failed (is ffmpeg/yt-dlp installed?):\n" + r.stderr[-1200:])
    return out


def run_faster(path, model, lang, prompt):
    from faster_whisper import WhisperModel
    device = os.environ.get("WHISPER_DEVICE", "cpu")
    try:
        m = WhisperModel(model, device=device, compute_type="int8")
        segs, info = m.transcribe(path, language=lang, initial_prompt=prompt, word_timestamps=True)
        words = [{"word": w.word, "start": w.start, "end": w.end} for s in segs for w in (s.words or [])]
    except RuntimeError as e:  # GPU libraries missing: fall back to CPU once
        if device == "cpu":
            raise
        print(f"GPU failed ({e}); retrying on CPU", file=sys.stderr)
        m = WhisperModel(model, device="cpu", compute_type="int8")
        segs, info = m.transcribe(path, language=lang, initial_prompt=prompt, word_timestamps=True)
        words = [{"word": w.word, "start": w.start, "end": w.end} for s in segs for w in (s.words or [])]
    return words, info.language


def run_openai(path, model, lang, prompt):
    import whisper
    m = whisper.load_model(model)
    r = m.transcribe(path, language=lang, initial_prompt=prompt, word_timestamps=True, fp16=False)
    words = [{"word": w["word"], "start": w["start"], "end": w["end"]}
             for s in r["segments"] for w in s.get("words", [])]
    return words, r.get("language")


def words_from_json(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict) and "words" in data:
        return data["words"], data.get("language")
    segs = data["segments"] if isinstance(data, dict) else data
    return [w for s in segs for w in s.get("words", [])], (data.get("language") if isinstance(data, dict) else None)


def pack(words, gap=GAP, max_words=14):
    lines, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] >= gap or len(cur) >= max_words):
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return [f"[{l[0]['start']:06.2f}-{l[-1]['end']:06.2f}] " + "".join(x["word"] for x in l).strip()
            for l in lines]


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", nargs="?", help="URL or local audio/video file")
    ap.add_argument("--from-json", help="pack an existing word-timestamp JSON instead")
    ap.add_argument("--engine", choices=["auto", "faster-whisper", "whisper"], default="auto")
    ap.add_argument("--model", default="small", help="tiny, base, small, medium, large-v3 (default small)")
    ap.add_argument("--language", help="force a language code; default is auto-detect")
    ap.add_argument("--prompt", help="jargon and names to spell right (Whisper initial_prompt)")
    ap.add_argument("--gap", type=float, default=GAP)
    ap.add_argument("-o", "--out", default="transcript")
    a = ap.parse_args()

    if a.from_json:
        words, lang = words_from_json(a.from_json)
    elif a.source:
        with tempfile.TemporaryDirectory() as tmp:
            audio = fetch_audio(a.source, tmp)
            engines = [a.engine] if a.engine != "auto" else ["faster-whisper", "whisper"]
            for eng in engines:
                try:
                    fn = run_faster if eng == "faster-whisper" else run_openai
                    words, lang = fn(audio, a.model, a.language, a.prompt)
                    break
                except ImportError:
                    continue
            else:
                sys.exit("no Whisper engine found: pip install faster-whisper (or openai-whisper)")
    else:
        ap.error("give a source or --from-json")

    lines = pack(words, a.gap)
    with open(a.out + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(a.out + ".json", "w", encoding="utf-8") as f:
        json.dump({"language": lang, "words": words}, f, ensure_ascii=False)
    dur = words[-1]["end"] if words else 0
    print(f"{len(words)} words, {len(lines)} lines, {dur:.1f}s, language={lang} -> {a.out}.txt")


if __name__ == "__main__":
    main()
