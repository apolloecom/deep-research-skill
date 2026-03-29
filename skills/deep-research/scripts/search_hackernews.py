#!/usr/bin/env python3
"""Search HackerNews via free Algolia API. No API key needed."""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_env, output_json, safe_request


def main():
    parser = argparse.ArgumentParser(description="Search HackerNews")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--sort", default="points", choices=["points", "date"])
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    # Search by relevance (sorted by points)
    endpoint = "https://hn.algolia.com/api/v1/search"
    if args.sort == "date":
        endpoint = "https://hn.algolia.com/api/v1/search_by_date"

    resp = safe_request(
        endpoint,
        params={
            "query": args.query,
            "tags": "story",
            "hitsPerPage": args.limit,
        },
    )

    if not resp["ok"]:
        output_json({
            "source": "hackernews",
            "results": [],
            "errors": [{"platform": "hackernews", "code": resp.get("status"), "reason": resp["reason"], "retryable": resp.get("retryable", False)}],
        })

    hits = resp["data"].get("hits", [])

    # Also fetch by date for a second perspective if sorting by points
    if args.sort == "points":
        resp2 = safe_request(
            "https://hn.algolia.com/api/v1/search_by_date",
            params={"query": args.query, "tags": "story", "hitsPerPage": 10},
        )
        if resp2["ok"]:
            existing_ids = {h.get("objectID") for h in hits}
            for h in resp2["data"].get("hits", []):
                if h.get("objectID") not in existing_ids:
                    hits.append(h)

    results = []
    for hit in hits[:args.limit]:
        story_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
        hn_url = f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
        results.append({
            "platform": "hackernews",
            "title": hit.get("title", ""),
            "url": story_url,
            "hn_discussion_url": hn_url,
            "author": hit.get("author", ""),
            "date": hit.get("created_at", ""),
            "content_snippet": (hit.get("story_text") or hit.get("comment_text") or "")[:500],
            "engagement": {
                "likes": hit.get("points", 0),
                "comments": hit.get("num_comments", 0),
                "views": None,
                "shares": None,
            },
            "spam_signals": {
                "account_age_days": None,
                "has_profile_pic": None,
                "follower_count": None,
                "is_repetitive_text": False,
            },
        })

    output_json({"source": "hackernews", "results": results, "errors": []})


if __name__ == "__main__":
    main()
