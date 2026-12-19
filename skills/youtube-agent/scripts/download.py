#!/usr/bin/env python3
"""Download YouTube video or audio with yt-dlp. Prints JSON with the resulting file paths.

Usage: download.py <url> [--audio] [--audio-format mp3] [--quality 1080|720|best] [--subs en]
                         [--outdir DIR] [--playlist-items 1-5]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--audio", action="store_true", help="extract audio only")
    ap.add_argument("--audio-format", default="mp3", choices=["mp3", "m4a", "opus", "wav", "flac"])
    ap.add_argument("--quality", default="1080", help="max video height (e.g. 720, 1080) or 'best'")
    ap.add_argument("--subs", help="also download subtitles in these languages, e.g. en,es")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--playlist-items", help="for playlists, e.g. 1-5 or 1,3,7 (default: single video only)")
    a = ap.parse_args()

    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        print("error: yt-dlp not installed. Run: pip install -U yt-dlp", file=sys.stderr)
        sys.exit(2)
    if not shutil.which("ffmpeg"):
        print("warning: ffmpeg not found; audio conversion and video+audio merging may fail", file=sys.stderr)

    os.makedirs(a.outdir, exist_ok=True)
    cmd = [sys.executable, "-m", "yt_dlp", "--no-progress", "--restrict-filenames",
           "-o", os.path.join(a.outdir, "%(title).80s [%(id)s].%(ext)s"),
           "--print", "after_move:filepath"]
    if a.playlist_items:
        cmd += ["--yes-playlist", "--playlist-items", a.playlist_items]
    else:
        cmd += ["--no-playlist"]
    if a.audio:
        cmd += ["-f", "bestaudio/best", "-x", "--audio-format", a.audio_format, "--audio-quality", "0"]
    else:
        h = "" if a.quality == "best" else f"[height<={int(a.quality)}]"
        cmd += ["-f", f"bv*{h}[ext=mp4]+ba[ext=m4a]/bv*{h}+ba/b{h}/b", "--merge-output-format", "mp4"]
    if a.subs:
        cmd += ["--write-subs", "--write-auto-subs", "--sub-langs", a.subs, "--convert-subs", "srt"]
    cmd.append(a.url)

    r = subprocess.run(cmd, capture_output=True, text=True)
    files = [l.strip() for l in r.stdout.splitlines() if l.strip() and os.path.exists(l.strip())]
    if r.returncode != 0 or not files:
        tail = "\n".join(r.stderr.strip().splitlines()[-5:])
        hint = ""
        if "Sign in to confirm" in tail or "HTTP Error 403" in tail:
            hint = "\nhint: try `pip install -U yt-dlp`; YouTube may also be blocking this network."
        print(f"error: yt-dlp failed (exit {r.returncode}):\n{tail}{hint}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps({"files": [{"path": f, "bytes": os.path.getsize(f)} for f in files]}, indent=2))


if __name__ == "__main__":
    main()
