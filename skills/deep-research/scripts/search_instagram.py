#!/usr/bin/env python3
"""Search Instagram via ScrapeCreators API."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_env, output_json, output_skip, safe_request, require_key


def main():
    parser = argparse.ArgumentParser(description="Search Instagram")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    load_env()
    api_key = require_key("SCRAPECREATORS_API_KEY", "Instagram")

    resp = safe_request(
        "https://api.scrapecreators.com/v2/instagram/reels/search",
        headers={"x-api-key": api_key},
        params={
            "query": args.query,
            "page": args.page,
        },
    )

    if not resp["ok"]:
        output_json({
            "source": "instagram",
            "results": [],
            "errors": [{"platform": "instagram", "code": resp.get("status"), "reason": resp["reason"], "retryable": resp.get("retryable", False)}],
        })

    data = resp["data"]
    reels = data if isinstance(data, list) else data.get("data", data.get("reels", data.get("results", [])))
    if not isinstance(reels, list):
        reels = []

    results = []
    for reel in reels[:args.limit]:
        if isinstance(reel, dict):
            shortcode = reel.get("shortcode") or reel.get("code", "")
            results.append({
                "platform": "instagram",
                "title": (reel.get("caption") or "")[:100],
                "url": reel.get("url") or (f"https://www.instagram.com/reel/{shortcode}/" if shortcode else ""),
                "author": reel.get("owner_username") or reel.get("username") or reel.get("author", ""),
                "date": reel.get("taken_at") or reel.get("created_at", ""),
                "content_snippet": (reel.get("caption") or "")[:500],
                "engagement": {
                    "likes": reel.get("like_count") or reel.get("likes", 0),
                    "comments": reel.get("comment_count") or reel.get("comments", 0),
                    "views": reel.get("play_count") or reel.get("views", 0),
                    "shares": None,
                },
                "spam_signals": {
                    "account_age_days": None,
                    "has_profile_pic": None,
                    "follower_count": reel.get("owner_follower_count"),
                    "is_repetitive_text": False,
                },
            })

    output_json({"source": "instagram", "results": results, "errors": []})


if __name__ == "__main__":
    main()
