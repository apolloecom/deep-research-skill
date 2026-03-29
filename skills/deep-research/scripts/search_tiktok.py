#!/usr/bin/env python3
"""Search TikTok via ScrapeCreators API."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_env, output_json, output_skip, safe_request, require_key


def main():
    parser = argparse.ArgumentParser(description="Search TikTok")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--sort", default="relevance", choices=["relevance", "likes", "date"])
    parser.add_argument("--date-posted", default="this-month", choices=["today", "this-week", "this-month", "last-three-months", "last-six-months"])
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    load_env()
    api_key = require_key("SCRAPECREATORS_API_KEY", "TikTok")

    resp = safe_request(
        "https://api.scrapecreators.com/v1/tiktok/search/keyword",
        headers={"x-api-key": api_key},
        params={
            "query": args.query,
            "sort_by": args.sort,
            "date_posted": args.date_posted,
            "region": "US",
            "trim": "true",
        },
    )

    if not resp["ok"]:
        output_json({
            "source": "tiktok",
            "results": [],
            "errors": [{"platform": "tiktok", "code": resp.get("status"), "reason": resp["reason"], "retryable": resp.get("retryable", False)}],
        })

    data = resp["data"]
    videos = data if isinstance(data, list) else data.get("data", data.get("videos", data.get("results", [])))
    if not isinstance(videos, list):
        videos = []

    results = []
    for video in videos[:args.limit]:
        if isinstance(video, dict):
            results.append({
                "platform": "tiktok",
                "title": video.get("description") or video.get("title", ""),
                "url": video.get("url") or video.get("video_url") or "",
                "author": video.get("author") or video.get("creator") or video.get("username", ""),
                "date": video.get("create_time") or video.get("created_at", ""),
                "content_snippet": (video.get("description") or "")[:500],
                "engagement": {
                    "likes": video.get("like_count") or video.get("likes", 0),
                    "comments": video.get("comment_count") or video.get("comments", 0),
                    "views": video.get("play_count") or video.get("views", 0),
                    "shares": video.get("share_count") or video.get("shares", 0),
                },
                "spam_signals": {
                    "account_age_days": None,
                    "has_profile_pic": None,
                    "follower_count": video.get("author_follower_count"),
                    "is_repetitive_text": False,
                },
            })

    output_json({"source": "tiktok", "results": results, "errors": []})


if __name__ == "__main__":
    main()
