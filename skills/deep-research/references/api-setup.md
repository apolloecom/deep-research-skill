# Deep Research - API Setup Guide

## Quick Start

Create the global config file:

```bash
mkdir -p ~/.config/deep-research
nano ~/.config/deep-research/.env
```

Add your API keys:

```env
# ScrapeCreators API Key (required for Reddit, YouTube, TikTok, Instagram, X)
# Get yours at: https://scrapecreators.com
SCRAPECREATORS_API_KEY=your_key_here
```

That's it! The skill works with just this one key for 5 platforms.

## What Works Without Any Keys

These sources work out of the box, no configuration needed:
- **Web Search**: Uses Claude's built-in WebSearch tool
- **HackerNews**: Uses the free Algolia API (no auth required)

## ScrapeCreators API Key

### What it unlocks
One API key enables search across 5 platforms:
- Reddit
- YouTube
- TikTok
- Instagram
- X/Twitter

### How to get it
1. Go to [scrapecreators.com](https://scrapecreators.com)
2. Create an account
3. Copy your API key from the dashboard
4. Add to your `.env` file as `SCRAPECREATORS_API_KEY=...`

### Pricing notes
- Each search costs approximately 1 credit
- A full research run searches up to 5 platforms = ~5 credits
- Check your remaining credits in the ScrapeCreators dashboard

## Project-Level Overrides

For per-project API keys (e.g., different ScrapeCreators accounts), create:

```
your-project/.claude/deep-research.env
```

This file takes precedence over the global `~/.config/deep-research/.env`.

## Environment Variable Reference

| Variable | Platforms | Required | Notes |
|----------|-----------|----------|-------|
| `SCRAPECREATORS_API_KEY` | Reddit, YouTube, TikTok, Instagram, X | No* | *Enables 5 additional sources |

## Troubleshooting

### "Quota exhausted" error
Your ScrapeCreators credits are used up. Options:
- Wait for monthly reset
- Upgrade your plan at scrapecreators.com
- The skill will automatically fall back to Web + HackerNews

### "Auth failed" error
Your API key may be invalid or expired:
1. Check the key at scrapecreators.com/dashboard
2. Ensure no extra spaces in your `.env` file
3. Regenerate the key if needed

### Rate limiting (429 errors)
The skill automatically retries with exponential backoff (1s, 3s, 9s).
If rate limiting persists, the platform is skipped and noted in the report.

### A platform returns 0 results
The skill automatically mutates the query and retries once.
If still 0 results, the platform is noted as "no results" in the Data Collection Status.

## Verifying Your Setup

Test that scripts can access your API:

```bash
# Test HackerNews (no key needed)
python3 ~/.claude/skills/deep-research/skills/deep-research/scripts/search_hackernews.py "AI"

# Test ScrapeCreators (needs key)
python3 ~/.claude/skills/deep-research/skills/deep-research/scripts/search_reddit.py "AI"
```

Expected: JSON output with results array. If missing key, you'll see:
```json
{"skipped": true, "reason": "SCRAPECREATORS_API_KEY not set. Skipping Reddit."}
```
