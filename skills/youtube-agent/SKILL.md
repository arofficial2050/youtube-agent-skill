---
name: youtube-agent
description: Work with YouTube videos and channels — fetch transcripts/captions and summarize or answer questions about a video, search YouTube and read video/channel/playlist metadata and stats via the YouTube Data API v3, download video or audio with yt-dlp, and produce channel analytics reports (upload cadence, views, engagement, top performers). Use this skill whenever the user pastes a youtube.com or youtu.be link, mentions a YouTube video, channel, @handle, playlist, Short, or creator, asks "what does this video say", wants a video summarized, wants to find videos on a topic, compare channels, grab an mp3 from a video, or analyze how a channel is performing — even if they don't say "YouTube" explicitly but the URL or context makes it clear.
compatibility: Python 3.9+. Optional pip packages youtube-transcript-api and yt-dlp; ffmpeg for audio extraction/merging. Search, metadata and analytics need a YouTube Data API v3 key in YOUTUBE_API_KEY.
---

# YouTube Agent

Four capabilities, each backed by a script in `scripts/` (run them with `python3 <skill-dir>/scripts/<name>.py --help` for full options). All scripts print JSON to stdout so you can read results directly or pipe them into further analysis; errors go to stderr with a non-zero exit code.

| Task | Script | Needs |
|---|---|---|
| Transcript / summary / Q&A | `transcript.py` | `youtube-transcript-api` (falls back to `yt-dlp`) — no API key |
| Search, video/channel/playlist metadata | `yt_api.py` | `YOUTUBE_API_KEY` |
| Download video or audio | `download.py` | `yt-dlp`, `ffmpeg` |
| Channel analytics report | `channel_report.py` | `YOUTUBE_API_KEY` |

`scripts/common.py` holds shared helpers (URL/ID parsing, API calls) — you don't need to call it directly.

## Setup (do this lazily, only for the capability you need)

```bash
pip install youtube-transcript-api yt-dlp   # transcripts / downloads
export YOUTUBE_API_KEY=...                  # search / metadata / analytics
```

If `YOUTUBE_API_KEY` is missing, tell the user what it unlocks and how to get one (Google Cloud Console → enable "YouTube Data API v3" → Credentials → API key). Don't ask them to paste the key into chat if the environment offers a secure credential mechanism; use that instead. Transcripts and downloads work without a key, so don't block those on it.

Accept any form of reference the user gives: full URLs (`watch?v=`, `youtu.be/`, `/shorts/`, `/live/`, `/embed/`), bare 11-char video IDs, channel URLs, `@handles`, `UC…` channel IDs, and playlist URLs. The scripts normalize these.

## 1. Transcripts & summaries

```bash
python3 scripts/transcript.py <url-or-id> [--lang en,es] [--format text|json|srt] [--timestamps] [--out file]
```

- Prefers manually-created captions over auto-generated; falls back through the requested languages, then to any available language (and reports which it used — mention this if it isn't the user's language, and translate when summarizing).
- Use `--timestamps` when summarizing anything longer than a few minutes, so the summary can cite moments as clickable links: `https://youtu.be/<id>?t=<seconds>`. People use summaries to decide which part to watch; timestamps make that possible.
- For long videos (transcript beyond ~20k words), write it to a file with `--out` and work through it in chunks rather than loading it all at once.

**Summary shape** (adapt to what was asked — a one-liner request gets a one-liner):

```
## <Video title> — <channel> (<duration>)
**TL;DR:** 1–2 sentences.
**Key points**
- [mm:ss](link) point…
**Notable quotes / data** (if any)
**Takeaways / action items** (if the content is instructional)
```

Ground everything in the transcript. Auto-captions mangle names and jargon — fix obvious mis-transcriptions using context (title, description) but don't invent content. If a video has no captions at all, say so and offer to download the audio (`download.py --audio`) for local speech-to-text if a tool like whisper is available.

## 2. Search & metadata (Data API v3)

```bash
python3 scripts/yt_api.py search "<query>" [--type video|channel|playlist] [--max 10] [--order relevance|date|viewCount|rating] [--published-after 2025-01-01] [--channel <ref>] [--duration short|medium|long]
python3 scripts/yt_api.py video <url-or-id> [more ids…]
python3 scripts/yt_api.py channel <url|@handle|UC-id>
python3 scripts/yt_api.py playlist <url-or-id> [--max 200]
python3 scripts/yt_api.py comments <url-or-id> [--max 100] [--order relevance|time]
```

- `search` results are enriched with stats and duration (one extra cheap `videos.list` call), because a bare search result without views/length is rarely what the user wants.
- **Quota matters:** the default daily quota is 10,000 units. `search` costs 100 units; `videos`, `channels`, `playlistItems`, `commentThreads` cost 1 each. Prefer listing a channel's uploads playlist over `search --channel` when you want "all videos from X". Don't loop searches unnecessarily.
- Present results as a compact table (title linked, channel, published date, duration, views, likes) — not raw JSON — unless the user wants data.

## 3. Download media (yt-dlp)

```bash
python3 scripts/download.py <url> [--audio] [--audio-format mp3|m4a|opus] [--quality 1080|720|best] [--subs en] [--outdir DIR] [--playlist-items 1-5]
```

- Downloads the video (merged best video+audio up to `--quality`, mp4) or, with `--audio`, extracts audio. Prints the resulting file path(s).
- Only download content the user has the right to download (their own uploads, Creative Commons, or for personal use where permitted). If the request is clearly about redistributing someone else's copyrighted content, mention YouTube's Terms of Service and copyright. Don't try to bypass DRM, paywalls (members-only), or age-gating via borrowed credentials.
- If yt-dlp errors with "Sign in to confirm you're not a bot" or 403s, try `pip install -U yt-dlp` first (YouTube changes frequently); if it still fails, report it plainly — the network may be blocking YouTube.

## 4. Channel analytics

```bash
python3 scripts/channel_report.py <url|@handle|UC-id> [--max-videos 50] [--out report.json]
```

Uses public data only (the Data API, not the owner-only YouTube Analytics API — so no watch time, CTR, retention, or revenue; say so if the user asks for those and point them to YouTube Studio or the Analytics API with OAuth). It returns:

- channel totals (subscribers, views, video count, created date)
- per-video rows: views, likes, comments, duration, published date, engagement rate `(likes+comments)/views`, views/day since publish
- aggregates: median views, mean engagement, uploads per week, Shorts (≤60s; ≤180s since 2024) vs long-form split, best weekday/hour (UTC) to publish, top/bottom 5 by views and by engagement

Turn that into an actual analysis, not a data dump: lead with 3–5 findings ("Shorts get 4× the views but half the engagement", "upload cadence dropped from 2/wk to 0.5/wk since June and median views fell with it"), then supporting tables. Use medians over means for views — one viral video skews everything. When comparing channels, run the report for each and compare like-for-like windows. If the user wants charts, build them from the JSON (the per-video rows are chart-ready).

## Troubleshooting

- `quotaExceeded` (403): daily quota spent; resets at midnight Pacific. Tell the user; don't retry.
- `keyInvalid` / `API key not valid`: the key is wrong or the API isn't enabled for that project.
- Transcript `TranscriptsDisabled` / `NoTranscriptFound`: captions are off; offer the audio + speech-to-text route.
- Network errors reaching youtube.com while googleapis.com works: the environment's network policy may block YouTube; transcripts/downloads need youtube.com, API calls only need www.googleapis.com.
