# youtube-agent-skill

Claude skills, voice profile and working files for the YouTube channel
[Aqib Ramzan Official (@AqibRamzanofficial01)](https://www.youtube.com/@AqibRamzanofficial01):
history and geopolitics in Urdu, on camera.

## What's here

| Folder | What it is |
|---|---|
| [`skills/youtube-agent/`](skills/youtube-agent/) | A Claude skill for YouTube data work: transcripts and summaries, search and metadata (YouTube Data API v3), downloading video/audio (yt-dlp), and public channel analytics |
| [`voice/voice.md`](voice/voice.md) | The channel's voice profile: Urdu teleprompter style, the Dekho Suno Jano storytelling theme, flow rules learned from Aqib's own edits, script length, title rules. The yt-* skills read it from `~/.claude/youtube/voice.md` |
| [`videos/ottoman-trade-routes/`](videos/ottoman-trade-routes/) | The Ottoman trade routes video: scripts (v1, v2 and Aqib's final edit), the SEO package with the Test & Compare plan |
| [`videos/reference-scripts/`](videos/reference-scripts/) | Earlier filmed scripts (Indus Valley, Mesopotamia, Muslims in China) the voice profile was built from |
| [`tools/`](tools/) | `md_to_word_rtl.py` (Markdown → Word with right-to-left Urdu) and `make_ottoman_thumbs.py` (thumbnails B and C from thumbnail A) |

## Setup

### 1. The youtube-agent skill

```bash
git clone https://github.com/arofficial2050/youtube-agent-skill.git
mkdir -p ~/.claude/skills
cp -r youtube-agent-skill/skills/youtube-agent ~/.claude/skills/
pip install youtube-transcript-api yt-dlp     # transcripts / downloads (ffmpeg needed for audio)
export YOUTUBE_API_KEY=...                    # search / metadata / analytics
```

Get an API key in Google Cloud Console: enable **YouTube Data API v3**, then **Credentials → API key**.
Never commit the key to this repository.

On claude.ai you can instead zip `skills/youtube-agent/` and upload it under Settings → Capabilities → Skills.

### 2. The content skills (yt-script, yt-package, yt-seo, …)

The 11 content skills (`/yt-script`, `/yt-package`, `/yt-edit`, `/yt-comment`, `/yt-plan`, `/yt-viral`,
`/yt-retention`, `/yt-shorts`, `/yt-seo`, `/yt-chapters`, `/yt-audit`) are a separate open-source project
by Jake Schincariol (MIT): **https://github.com/Jakeschincariol/youtube-agent-skill**. They are not copied
here. Install them from there:

```bash
git clone https://github.com/Jakeschincariol/youtube-agent-skill.git jake-yt-skills
cp -r jake-yt-skills/skills/yt-* ~/.claude/skills/
```

or as a Claude Code plugin:

```
/plugin marketplace add Jakeschincariol/youtube-agent-skill
/plugin install youtube-agent
```

### 3. The voice profile

```bash
mkdir -p ~/.claude/youtube
cp youtube-agent-skill/voice/voice.md ~/.claude/youtube/voice.md
```

On claude.ai, skills can't read files on your computer: attach `voice.md` to the chat, or add it to a
Project's knowledge so every chat in that Project has it.

## Tools

```bash
pip install python-docx                       # plus pandoc
python3 tools/md_to_word_rtl.py script.md script.docx

pip install pillow numpy opencv-python-headless
python3 tools/make_ottoman_thumbs.py thumb_A.webp out/ --font /path/to/BoldFont.otf
```

`make_ottoman_thumbs.py` needs thumbnail A (BINA JANG KE?) as input; the image itself is not in this
repository.
