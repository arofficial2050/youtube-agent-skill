"""Shared helpers: ID parsing and YouTube Data API v3 calls (stdlib only)."""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://www.googleapis.com/youtube/v3/"

_VIDEO_PATTERNS = [
    r"(?:v=|vi=)([A-Za-z0-9_-]{11})",
    r"youtu\.be/([A-Za-z0-9_-]{11})",
    r"/(?:shorts|live|embed|v|e)/([A-Za-z0-9_-]{11})",
]


def die(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def video_id(ref):
    ref = ref.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", ref):
        return ref
    for p in _VIDEO_PATTERNS:
        m = re.search(p, ref)
        if m:
            return m.group(1)
    die(f"could not find a video ID in {ref!r}")


def playlist_id(ref):
    m = re.search(r"[?&]list=([A-Za-z0-9_-]+)", ref)
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{12,}", ref.strip()):
        return ref.strip()
    die(f"could not find a playlist ID in {ref!r}")


def parse_channel_ref(ref):
    """Return (kind, value) where kind is 'id', 'handle', or 'username'."""
    ref = ref.strip()
    m = re.search(r"/channel/(UC[A-Za-z0-9_-]{22})", ref)
    if m:
        return "id", m.group(1)
    if re.fullmatch(r"UC[A-Za-z0-9_-]{22}", ref):
        return "id", ref
    m = re.search(r"/@([A-Za-z0-9._-]+)", ref) or re.fullmatch(r"@([A-Za-z0-9._-]+)", ref)
    if m:
        return "handle", "@" + m.group(1)
    m = re.search(r"/user/([A-Za-z0-9._-]+)", ref)
    if m:
        return "username", m.group(1)
    m = re.search(r"/c/([A-Za-z0-9._-]+)", ref)
    if m:  # legacy custom URLs: best effort via handle
        return "handle", "@" + m.group(1)
    if re.fullmatch(r"[A-Za-z0-9._-]+", ref):
        return "handle", "@" + ref
    die(f"could not parse channel reference {ref!r}")


def api_key():
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        die("YOUTUBE_API_KEY is not set. Create a key in Google Cloud Console "
            "(enable 'YouTube Data API v3' -> Credentials -> API key).", 2)
    return key


def api(endpoint, **params):
    params = {k: v for k, v in params.items() if v is not None}
    params["key"] = api_key()
    url = API_BASE + endpoint + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e)["error"]
            reason = (err.get("errors") or [{}])[0].get("reason", "")
            die(f"API {e.code} {reason}: {err.get('message')}", 3)
        except (ValueError, KeyError):
            die(f"API HTTP {e.code} for {endpoint}", 3)
    except urllib.error.URLError as e:
        die(f"network error reaching googleapis.com: {e.reason}", 4)


def chunks(seq, n=50):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def iso_duration_seconds(d):
    """PT1H2M3S -> 3723. Returns None for missing/live."""
    if not d:
        return None
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d)
    if not m:
        return None
    days, h, mi, s = (int(x or 0) for x in m.groups())
    return days * 86400 + h * 3600 + mi * 60 + s


def fmt_duration(sec):
    if sec is None:
        return None
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def resolve_channel(ref, parts="snippet,statistics,contentDetails,brandingSettings"):
    kind, val = parse_channel_ref(ref)
    if kind == "id":
        res = api("channels", part=parts, id=val)
    elif kind == "handle":
        res = api("channels", part=parts, forHandle=val)
    else:
        res = api("channels", part=parts, forUsername=val)
    items = res.get("items") or []
    if not items:
        die(f"channel not found: {ref}")
    return items[0]


def fetch_videos(ids):
    """Full video resources for up to N ids (batched by 50)."""
    out = []
    for batch in chunks(list(ids)):
        res = api("videos", part="snippet,statistics,contentDetails", id=",".join(batch))
        out.extend(res.get("items", []))
    return out


def video_summary(v):
    sn, st, cd = v.get("snippet", {}), v.get("statistics", {}), v.get("contentDetails", {})
    secs = iso_duration_seconds(cd.get("duration"))
    num = lambda k: int(st[k]) if k in st else None
    return {
        "id": v["id"],
        "url": f"https://youtu.be/{v['id']}",
        "title": sn.get("title"),
        "channel": sn.get("channelTitle"),
        "channel_id": sn.get("channelId"),
        "published_at": sn.get("publishedAt"),
        "duration_seconds": secs,
        "duration": fmt_duration(secs),
        "views": num("viewCount"),
        "likes": num("likeCount"),
        "comments": num("commentCount"),
        "tags": sn.get("tags", []),
        "description": sn.get("description"),
        "live": sn.get("liveBroadcastContent"),
    }


def uploads_video_ids(channel, max_videos):
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    return playlist_video_ids(uploads, max_videos)


def playlist_video_ids(pid, max_videos):
    ids, token = [], None
    while len(ids) < max_videos:
        res = api("playlistItems", part="contentDetails", playlistId=pid,
                  maxResults=min(50, max_videos - len(ids)), pageToken=token)
        ids += [i["contentDetails"]["videoId"] for i in res.get("items", [])]
        token = res.get("nextPageToken")
        if not token:
            break
    return ids


def emit(obj, out=None):
    text = json.dumps(obj, indent=2, ensure_ascii=False)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(json.dumps({"written": out}))
    else:
        print(text)
