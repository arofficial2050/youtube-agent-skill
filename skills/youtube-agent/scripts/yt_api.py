#!/usr/bin/env python3
"""YouTube Data API v3 helper: search, video, channel, playlist, comments. Needs YOUTUBE_API_KEY.

Quota cost: search=100 units; video/channel/playlist/comments=1 unit per page.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (api, emit, fetch_videos, playlist_id, playlist_video_ids,  # noqa: E402
                    resolve_channel, video_id, video_summary)


def cmd_search(a):
    params = dict(part="snippet", q=a.query, type=a.type, maxResults=min(a.max, 50), order=a.order,
                  publishedAfter=(a.published_after + "T00:00:00Z") if a.published_after else None,
                  videoDuration=a.duration if a.type == "video" else None,
                  regionCode=a.region, relevanceLanguage=a.lang)
    if a.channel:
        params["channelId"] = resolve_channel(a.channel, parts="id")["id"]
    items = api("search", **params).get("items", [])
    if a.type == "video":
        ids = [i["id"]["videoId"] for i in items if "videoId" in i["id"]]
        full = {v["id"]: video_summary(v) for v in fetch_videos(ids)}
        results = []
        for i in ids:
            if i in full:
                r = full[i]
                r["description"] = (r["description"] or "")[:300]
                r.pop("tags", None)
                results.append(r)
    else:
        key = {"channel": "channelId", "playlist": "playlistId"}[a.type]
        results = [{"id": i["id"][key], "title": i["snippet"]["title"],
                    "channel": i["snippet"]["channelTitle"],
                    "description": i["snippet"]["description"],
                    "published_at": i["snippet"]["publishedAt"]} for i in items]
    emit({"query": a.query, "type": a.type, "results": results}, a.out)


def cmd_video(a):
    vids = fetch_videos([video_id(v) for v in a.videos])
    emit([video_summary(v) for v in vids], a.out)


def cmd_channel(a):
    c = resolve_channel(a.channel)
    sn, st = c["snippet"], c.get("statistics", {})
    emit({
        "id": c["id"], "title": sn.get("title"), "handle": sn.get("customUrl"),
        "url": f"https://www.youtube.com/channel/{c['id']}",
        "description": sn.get("description"), "country": sn.get("country"),
        "created_at": sn.get("publishedAt"),
        "subscribers": int(st["subscriberCount"]) if "subscriberCount" in st else None,
        "subscribers_hidden": st.get("hiddenSubscriberCount"),
        "views": int(st.get("viewCount", 0)), "videos": int(st.get("videoCount", 0)),
        "uploads_playlist": c["contentDetails"]["relatedPlaylists"]["uploads"],
        "keywords": c.get("brandingSettings", {}).get("channel", {}).get("keywords"),
    }, a.out)


def cmd_playlist(a):
    pid = playlist_id(a.playlist)
    meta = (api("playlists", part="snippet,contentDetails", id=pid).get("items") or [{}])[0]
    ids = playlist_video_ids(pid, a.max)
    vids = [video_summary(v) for v in fetch_videos(ids)]
    for v in vids:
        v["description"] = (v["description"] or "")[:200]
    emit({"id": pid, "title": meta.get("snippet", {}).get("title"),
          "channel": meta.get("snippet", {}).get("channelTitle"),
          "item_count": meta.get("contentDetails", {}).get("itemCount"),
          "total_duration_seconds": sum(v["duration_seconds"] or 0 for v in vids),
          "videos": vids}, a.out)


def cmd_comments(a):
    vid = video_id(a.video)
    out, token = [], None
    while len(out) < a.max:
        res = api("commentThreads", part="snippet", videoId=vid, order=a.order, textFormat="plainText",
                  maxResults=min(100, a.max - len(out)), pageToken=token)
        for t in res.get("items", []):
            c = t["snippet"]["topLevelComment"]["snippet"]
            out.append({"author": c.get("authorDisplayName"), "text": c.get("textDisplay"),
                        "likes": c.get("likeCount"), "published_at": c.get("publishedAt"),
                        "replies": t["snippet"].get("totalReplyCount")})
        token = res.get("nextPageToken")
        if not token:
            break
    emit({"video_id": vid, "comments": out}, a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", help="write JSON to file")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--type", choices=["video", "channel", "playlist"], default="video")
    s.add_argument("--max", type=int, default=10)
    s.add_argument("--order", choices=["relevance", "date", "viewCount", "rating", "title"], default="relevance")
    s.add_argument("--published-after", help="YYYY-MM-DD")
    s.add_argument("--channel", help="restrict to a channel (url, @handle, or UC id)")
    s.add_argument("--duration", choices=["any", "short", "medium", "long"],
                   help="short <4min, medium 4-20min, long >20min")
    s.add_argument("--region", help="ISO country code, e.g. US")
    s.add_argument("--lang", help="relevance language, e.g. en")
    s.set_defaults(fn=cmd_search)

    v = sub.add_parser("video")
    v.add_argument("videos", nargs="+")
    v.set_defaults(fn=cmd_video)

    c = sub.add_parser("channel")
    c.add_argument("channel")
    c.set_defaults(fn=cmd_channel)

    p = sub.add_parser("playlist")
    p.add_argument("playlist")
    p.add_argument("--max", type=int, default=200)
    p.set_defaults(fn=cmd_playlist)

    m = sub.add_parser("comments")
    m.add_argument("video")
    m.add_argument("--max", type=int, default=100)
    m.add_argument("--order", choices=["relevance", "time"], default="relevance")
    m.set_defaults(fn=cmd_comments)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
