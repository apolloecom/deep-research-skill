#!/usr/bin/env python3
"""Search Reddit via ScrapeCreators API."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_env, output_json, output_skip, safe_request, require_key


def main():
    parser = argparse.ArgumentParser(description="Search Reddit")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--sort", default="relevance", choices=["relevance", "hot", "top", "new"])
    parser.add_argument("--timeframe", default="month", choices=["hour", "day", "week", "month", "year", "all"])
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    load_env()
    api_key = require_key("SCRAPECREATORS_API_KEY", "Reddit")

    resp = safe_request(
        "https://api.scrapecreators.com/v1/reddit/search",
        headers={"x-api-key": api_key},
        params={
            "query": args.query,
            "sort": args.sort,
            "timeframe": args.timeframe,
            "trim": "true",
        },
    )

    if not resp["ok"]:
        output_json({
            "source": "reddit",
            "results": [],
            "errors": [{"platform": "reddit", "code": resp.get("status"), "reason": resp["reason"], "retryable": resp.get("retryable", False)}],
        })

    data = resp["data"]
    posts = data if isinstance(data, list) else data.get("data", data.get("posts", data.get("results", [])))
    if not isinstance(posts, list):
        posts = []

    results = []
    for post in posts[:args.limit]:
        if isinstance(post, dict):
            results.append({
                "platform": "reddit",
                "title": post.get("title", ""),
                "url": post.get("url") or post.get("permalink") or "",
                "author": post.get("author", ""),
                "date": post.get("created_utc") or post.get("created", ""),
                "content_snippet": (post.get("selftext") or post.get("body") or "")[:500],
                "engagement": {
                    "likes": post.get("score") or post.get("ups", 0),
                    "comments": post.get("num_comments", 0),
                    "views": None,
                    "shares": None,
                },
                "spam_signals": {
                    "account_age_days": None,
                    "has_profile_pic": None,
                    "follower_count": None,
                    "is_repetitive_text": False,
                },
                "subreddit": post.get("subreddit", ""),
                "upvote_ratio": post.get("upvote_ratio"),
            })

    output_json({"source": "reddit", "results": results, "errors": []})


if __name__ == "__main__":
    main()
