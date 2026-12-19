#!/usr/bin/env python3
"""Public-data channel analytics via the YouTube Data API v3. Needs YOUTUBE_API_KEY.

Usage: channel_report.py <url|@handle|UC-id> [--max-videos 50] [--shorts-max-seconds 180] [--out FILE]
Quota: ~1 unit per 50 videos plus 1 for the channel — cheap.
"""
import argparse
import os
import statistics as stats
import sys
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import emit, fetch_videos, resolve_channel, uploads_video_ids, video_summary  # noqa: E402

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def agg(rows):
    if not rows:
        return {}
    views = [r["views"] or 0 for r in rows]
    eng = [r["engagement_rate"] for r in rows if r["engagement_rate"] is not None]
    return {
        "count": len(rows),
        "median_views": int(stats.median(views)),
        "mean_views": int(stats.mean(views)),
        "total_views": sum(views),
        "median_engagement_rate": round(stats.median(eng), 4) if eng else None,
        "median_views_per_day": round(stats.median(r["views_per_day"] for r in rows), 1),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel")
    ap.add_argument("--max-videos", type=int, default=50)
    ap.add_argument("--shorts-max-seconds", type=int, default=180,
                    help="videos at or under this length count as Shorts (YouTube allows up to 180s since Oct 2024)")
    ap.add_argument("--out")
    a = ap.parse_args()

    ch = resolve_channel(a.channel)
    ids = uploads_video_ids(ch, a.max_videos)
    now = datetime.now(timezone.utc)

    rows = []
    for v in fetch_videos(ids):
        s = video_summary(v)
        if s["live"] in ("live", "upcoming"):
            continue
        pub = parse_dt(s["published_at"])
        age_days = max((now - pub).total_seconds() / 86400, 1)
        views = s["views"] or 0
        inter = (s["likes"] or 0) + (s["comments"] or 0)
        rows.append({
            "id": s["id"], "url": s["url"], "title": s["title"], "published_at": s["published_at"],
            "weekday_utc": WEEKDAYS[pub.weekday()], "hour_utc": pub.hour,
            "duration_seconds": s["duration_seconds"], "duration": s["duration"],
            "is_short": (s["duration_seconds"] or 0) <= a.shorts_max_seconds,
            "views": s["views"], "likes": s["likes"], "comments": s["comments"],
            "engagement_rate": round(inter / views, 4) if views else None,
            "views_per_day": round(views / age_days, 1), "age_days": round(age_days, 1),
        })
    rows.sort(key=lambda r: r["published_at"], reverse=True)

    sn, st = ch["snippet"], ch.get("statistics", {})
    report = {
        "channel": {
            "id": ch["id"], "title": sn.get("title"), "handle": sn.get("customUrl"),
            "created_at": sn.get("publishedAt"), "country": sn.get("country"),
            "subscribers": int(st["subscriberCount"]) if "subscriberCount" in st else None,
            "total_views": int(st.get("viewCount", 0)), "total_videos": int(st.get("videoCount", 0)),
        },
        "window": {}, "overall": agg(rows),
        "shorts": agg([r for r in rows if r["is_short"]]),
        "long_form": agg([r for r in rows if not r["is_short"]]),
        "notes": ["Public Data API only: no watch time, CTR, retention, impressions or revenue.",
                  "Older videos have had longer to accumulate views; compare views_per_day across ages."],
    }
    if rows:
        first, last = parse_dt(rows[-1]["published_at"]), parse_dt(rows[0]["published_at"])
        span_weeks = max((last - first).days / 7, 1)
        report["window"] = {"videos_analyzed": len(rows), "from": rows[-1]["published_at"],
                            "to": rows[0]["published_at"],
                            "uploads_per_week": round(len(rows) / span_weeks, 2),
                            "days_since_last_upload": round((now - last).total_seconds() / 86400, 1)}

        # Halves comparison: is the channel trending up or down?
        half = len(rows) // 2
        if half >= 3:
            report["trend"] = {"recent_half": agg(rows[:half]), "older_half": agg(rows[half:])}

        def by(key):
            groups = {}
            for r in rows:
                groups.setdefault(r[key], []).append(r["views_per_day"])
            return sorted(({key: k, "uploads": len(v), "median_views_per_day": round(stats.median(v), 1)}
                           for k, v in groups.items()), key=lambda x: -x["median_views_per_day"])
        report["by_weekday_utc"] = by("weekday_utc")
        report["by_hour_utc"] = by("hour_utc")[:6]
        report["upload_weekday_counts"] = dict(Counter(r["weekday_utc"] for r in rows))

        brief = lambda r: {k: r[k] for k in ("title", "url", "published_at", "views", "engagement_rate",
                                             "views_per_day", "is_short")}
        report["top_by_views"] = [brief(r) for r in sorted(rows, key=lambda r: -(r["views"] or 0))[:5]]
        report["bottom_by_views"] = [brief(r) for r in sorted(rows, key=lambda r: r["views"] or 0)[:5]]
        with_eng = [r for r in rows if r["engagement_rate"] is not None and (r["views"] or 0) >= 100]
        report["top_by_engagement"] = [brief(r) for r in sorted(with_eng, key=lambda r: -r["engagement_rate"])[:5]]
    report["videos"] = rows
    emit(report, a.out)


if __name__ == "__main__":
    main()
