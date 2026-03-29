# Deep Research - Shared Schemas & Guidelines

## Task Handover Schema (Scout → Sub-Agent)

Every sub-agent receives a task in this JSON structure:

```json
{
  "task_id": "search-{group}-001",
  "platforms": ["reddit", "hackernews"],
  "query": {
    "primary": "original user query",
    "variants": [
      "simplified/broadened variant",
      "synonym-based variant"
    ]
  },
  "config": {
    "max_results_per_platform": 15,
    "timeout_seconds": 30,
    "retry_on_empty": true,
    "max_retries": 1
  },
  "scripts_path": "${CLAUDE_PLUGIN_ROOT}/skills/deep-research/scripts"
}
```

## Result Schema (Sub-Agent → Scout)

Every sub-agent MUST return this exact JSON structure:

```json
{
  "task_id": "echo back the task_id for correlation",
  "platforms_searched": ["reddit", "hackernews"],
  "results": [
    {
      "platform": "reddit|x|youtube|tiktok|instagram|hackernews|web",
      "title": "Result title or first 100 chars",
      "url": "Full URL",
      "author": "Author name or null",
      "date": "ISO 8601 date string or null",
      "content_snippet": "First 500 chars of content",
      "engagement": {
        "likes": 0,
        "comments": 0,
        "views": null,
        "shares": null
      },
      "spam_signals": {
        "account_age_days": null,
        "has_profile_pic": null,
        "follower_count": null,
        "is_repetitive_text": false
      }
    }
  ],
  "errors": [
    {
      "platform": "reddit",
      "code": 429,
      "reason": "Rate limited",
      "retryable": true
    }
  ],
  "query_mutations_used": ["broadened: removed date qualifier"]
}
```

## Scoring Guidelines

### Topic Classification
Classify the query into one of: `tech`, `business`, `consumer`, `culture`
- **tech**: programming, AI, tools, infrastructure, developer topics
- **business**: markets, B2B, enterprise, finance, strategy
- **consumer**: products, apps, lifestyle, shopping, reviews
- **culture**: trends, social media, entertainment, memes, current events

### Temporal Half-Life Selection
- **Trending/news** (keywords: "latest", "new", "2025", "2026"): half_life = 7 days
- **Product/market research** (default): half_life = 15 days
- **Evergreen/technical concepts**: half_life = 60 days

### Source Authority Matrix
| Platform | Tech | Business | Consumer | Culture |
|----------|------|----------|----------|---------|
| Web | 0.7 | 0.8 | 0.6 | 0.5 |
| Reddit | 0.8 | 0.5 | 0.9 | 0.7 |
| X | 0.6 | 0.6 | 0.5 | 0.8 |
| YouTube | 0.7 | 0.4 | 0.8 | 0.7 |
| HackerNews | 0.9 | 0.7 | 0.3 | 0.2 |
| TikTok | 0.3 | 0.2 | 0.7 | 0.9 |
| Instagram | 0.2 | 0.3 | 0.8 | 0.8 |

### Engagement Platform Norms (for normalization)
| Platform | Metric | Median "Normal" |
|----------|--------|----------------|
| Reddit | upvotes | 50 |
| Reddit | comments | 15 |
| X | likes | 20 |
| X | retweets | 5 |
| YouTube | views | 5000 |
| YouTube | likes | 100 |
| TikTok | views | 10000 |
| TikTok | likes | 500 |
| Instagram | likes | 200 |
| HackerNews | points | 30 |

### Anti-Spam Penalty Rules
- X: no profile pic → +0.15 penalty
- X: <10 followers → +0.20 penalty
- X: >50 tweets/day → +0.30 penalty
- YouTube: high views + 0 comments → +0.40 penalty
- Reddit: account <30 days old → +0.20 penalty
- All platforms: repetitive text → +0.40 penalty
- Maximum total spam penalty: 0.80 (never fully zero a result on spam alone)
