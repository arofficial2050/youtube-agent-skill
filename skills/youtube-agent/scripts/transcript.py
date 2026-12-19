#!/usr/bin/env python3
"""Fetch a YouTube transcript. Tries youtube-transcript-api, falls back to yt-dlp subtitles.

Usage: transcript.py <url-or-id> [--lang en,es] [--format text|json|srt] [--timestamps] [--out FILE]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import die, video_id  # noqa: E402


def ts(sec):
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def via_api(vid, langs):
    from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore

    # Support both the >=1.0 instance API and the legacy class-method API.
    if hasattr(YouTubeTranscriptApi, "list_transcripts"):
        tlist = YouTubeTranscriptApi.list_transcripts(vid)
    else:
        tlist = YouTubeTranscriptApi().list(vid)

    chosen = None
    for finder in ("find_manually_created_transcript", "find_generated_transcript"):
        try:
            chosen = getattr(tlist, finder)(langs)
            break
        except Exception:
            pass
    if chosen is None:
        chosen = next(iter(tlist))  # any language
    raw = chosen.fetch()
    if hasattr(raw, "to_raw_data"):
        raw = raw.to_raw_data()
    segs = [{"start": float(s["start"]), "duration": float(s.get("duration", 0)), "text": s["text"]}
            for s in raw]
    return segs, {"language": chosen.language_code, "auto_generated": chosen.is_generated,
                  "source": "youtube-transcript-api"}


def parse_vtt(text):
    segs, last = [], None
    blocks = re.split(r"\n\s*\n", text)
    for b in blocks:
        m = re.search(r"(\d+):(\d+):(\d+)\.(\d+)\s+-->\s+(\d+):(\d+):(\d+)\.(\d+)", b)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        lines = b[m.end():].strip().splitlines()
        txt = " ".join(re.sub(r"<[^>]+>", "", l).strip() for l in lines).strip()
        if not txt or txt == last:  # auto-captions repeat rolling lines
            continue
        last = txt
        segs.append({"start": start, "duration": end - start, "text": txt})
    return segs


def via_ytdlp(vid, langs):
    with tempfile.TemporaryDirectory() as d:
        cmd = [sys.executable, "-m", "yt_dlp", "--skip-download", "--write-subs", "--write-auto-subs",
               "--sub-langs", ",".join(langs + [l + ".*" for l in langs]), "--sub-format", "vtt",
               "-o", os.path.join(d, "%(id)s.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        files = sorted(f for f in os.listdir(d) if f.endswith(".vtt"))
        if not files:
            raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "no subtitles")
        f = files[0]
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            segs = parse_vtt(fh.read())
        lang = f.split(".")[-2]
        return segs, {"language": lang, "auto_generated": None, "source": "yt-dlp"}


def render(segs, fmt, timestamps, vid):
    if fmt == "json":
        return json.dumps(segs, indent=1, ensure_ascii=False)
    if fmt == "srt":
        out = []
        for i, s in enumerate(segs, 1):
            def c(t):
                ms = int(round((t % 1) * 1000))
                t = int(t)
                return f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d},{ms:03d}"
            out.append(f"{i}\n{c(s['start'])} --> {c(s['start'] + s['duration'])}\n{s['text']}\n")
        return "\n".join(out)
    if timestamps:
        # Group into ~30s paragraphs so the output stays readable.
        out, buf, para_start = [], [], None
        for s in segs:
            if para_start is None:
                para_start = s["start"]
            buf.append(s["text"].replace("\n", " "))
            if s["start"] - para_start >= 30:
                out.append(f"[{ts(para_start)}](https://youtu.be/{vid}?t={int(para_start)}) " + " ".join(buf))
                buf, para_start = [], None
        if buf:
            out.append(f"[{ts(para_start)}](https://youtu.be/{vid}?t={int(para_start)}) " + " ".join(buf))
        return "\n\n".join(out)
    return re.sub(r"\s+", " ", " ".join(s["text"] for s in segs)).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--lang", default="en", help="comma-separated preference order (default: en)")
    ap.add_argument("--format", choices=["text", "json", "srt"], default="text")
    ap.add_argument("--timestamps", action="store_true", help="text format: ~30s paragraphs with timestamp links")
    ap.add_argument("--out", help="write transcript to this file instead of stdout")
    a = ap.parse_args()

    vid = video_id(a.video)
    langs = [l.strip() for l in a.lang.split(",") if l.strip()]
    errors = []
    segs = meta = None
    for fn in (via_api, via_ytdlp):
        try:
            segs, meta = fn(vid, langs)
            if segs:
                break
        except ImportError:
            errors.append(f"{fn.__name__}: package not installed")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{fn.__name__}: {type(e).__name__}: {str(e).strip()[:300]}")
    if not segs:
        die("no transcript available. " + " | ".join(errors) +
            "\nInstall with: pip install youtube-transcript-api yt-dlp")

    text = render(segs, a.format, a.timestamps, vid)
    words = len(" ".join(s["text"] for s in segs).split())
    meta.update({"video_id": vid, "segments": len(segs), "words": words,
                 "duration_seconds": int(segs[-1]["start"] + segs[-1]["duration"])})
    print(json.dumps(meta), file=sys.stderr)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(json.dumps({"written": a.out, **meta}))
    else:
        print(text)


if __name__ == "__main__":
    main()
