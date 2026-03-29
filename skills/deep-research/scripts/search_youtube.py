#!/usr/bin/env python3
"""Search YouTube via ScrapeCreators API."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_env, output_json, output_skip, safe_request, require_key


def main():
    parser = argparse.ArgumentParser(description="Search YouTube")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--upload-date", default="this_month", choices=["this_month", "this_week", "today", "this_year"])
    parser.add_argument("--sort-by", default="relevance", choices=["relevance", "date", "views", "rating"])
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    load_env()
    api_key = require_key("SCRAPECREATORS_API_KEY", "YouTube")

    resp = safe_request(
        "https://api.scrapecreators.com/v1/youtube/search",
        headers={"x-api-key": api_key},
        params={
            "query": args.query,
            "uploadDate": args.upload_date,
            "sortBy": args.sort_by,
        },
    )

    if not resp["ok"]:
        output_json({
            "source": "youtube",
            "results": [],
            "errors": [{"platform": "youtube", "code": resp.get("status"), "reason": resp["reason"], "retryable": resp.get("retryable", False)}],
        })

    data = resp["data"]
    videos = data if isinstance(data, list) else data.get("videos", data.get("data", data.get("results", [])))
    if not isinstance(videos, list):
        videos = []

    results = []
    for video in videos[:args.limit]:
        if isinstance(video, dict):
            results.append({
                "platform": "youtube",
                "title": video.get("title", ""),
                "url": video.get("url") or video.get("link") or "",
                "author": video.get("channel") or video.get("channelTitle") or video.get("author", ""),
                "date": video.get("publish_time") or video.get("publishedAt") or video.get("uploaded", ""),
                "content_snippet": (video.get("description") or "")[:500],
                "engagement": {
                    "likes": video.get("like_count") or video.get("likes", 0),
                    "comments": video.get("comment_count") or video.get("comments", 0),
                    "views": video.get("view_count") or video.get("views", 0),
                    "shares": None,
                },
                "spam_signals": {
                    "account_age_days": None,
                    "has_profile_pic": None,
                    "follower_count": None,
                    "is_repetitive_text": False,
                },
                "duration": video.get("duration", ""),
            })

    output_json({"source": "youtube", "results": results, "errors": []})


if __name__ == "__main__":
    main()
