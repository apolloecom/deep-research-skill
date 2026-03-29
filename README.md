# Deep Research

**Autonomous multi-source research agent for Claude Code.** Searches 7 platforms in parallel, scores results with anti-spam heuristics, and synthesizes findings into cited reports with PDF output.

Built on the **Scout + Agent Pool** architecture pattern — one coordinator dispatching parallel search agents across Web, Reddit, X/Twitter, YouTube, TikTok, Instagram, and HackerNews.

## Key Features

- **7-Source Parallel Search** — Web, Reddit, X, YouTube, TikTok, Instagram, HackerNews searched simultaneously via Scout + Sub-Agent Pool
- **Self-Correction** — Zero results? The agent automatically mutates the query (broaden, simplify, synonym, split) and retries. No human intervention needed
- **Anti-Spam Scoring** — Log-normalized engagement metrics with bot detection heuristics per platform. Catches view-botted YouTube videos, fake X accounts, and young Reddit spam accounts
- **Relevance Scoring** — Four-factor formula: content relevance (0.35) + temporal decay (0.25) + source authority (0.20) + engagement quality (0.20) - spam penalty
- **Graceful Degradation** — Missing API keys? Sources are skipped silently. Quota exhausted? Remaining sources continue. Every failure is logged, never fatal
- **Executive Summary** — Decision-ready actionable insights before the detailed analysis
- **Triple Output** — Markdown report + raw JSON data + PDF via `/pdf` skill
- **NEVER STOP** — Fully autonomous execution. No pausing, no asking, no stopping until synthesis is complete

## Architecture

```
Parent (SKILL.md)
  │
  ├─ Phase 0: Config discovery (silent)
  ├─ Phase 1: Topic analysis + query variants
  │
  ├─ Phase 2: Dispatch Scout Agent ──────────────────────┐
  │     Scout dispatches 4 agents IN PARALLEL:           │
  │       Agent 1: Web (WebSearch) + HackerNews          │
  │       Agent 2: Reddit                                │
  │       Agent 3: YouTube + TikTok + Instagram          │
  │       Agent 4: X/Twitter                             │
  │     Scout collects + merges all results              │
  │                                                      │
  ├─ Phase 3: Scoring + deduplication ◄──────────────────┘
  ├─ Phase 4: Synthesis with Executive Summary
  └─ Phase 5: Output (Markdown + JSON + PDF)
```

## Installation

### Quick Install

```bash
git clone https://github.com/shayr1/deep-research-skill.git
cd deep-research-skill
./install.sh
```

### Manual Install

```bash
# Copy skill to Claude Code's skill directory
cp -r . ~/.claude/skills/deep-research

# Create config directory
mkdir -p ~/.config/deep-research
cp .env.example ~/.config/deep-research/.env
```

### Plugin Marketplace (coming soon)

```
/plugin marketplace add shayr1/deep-research-skill
/plugin install deep-research
```

## Configuration

### API Keys

Create `~/.config/deep-research/.env`:

```env
# ScrapeCreators API Key — enables Reddit, YouTube, TikTok, Instagram, X
# Get yours at: https://scrapecreators.com
SCRAPECREATORS_API_KEY=your_key_here
```

**One key unlocks 5 platforms.** Web + HackerNews work without any keys.

### What works without keys

| Source | Requires Key | API |
|--------|-------------|-----|
| Web | No | Claude's built-in WebSearch |
| HackerNews | No | Free Algolia API |
| Reddit | Yes | ScrapeCreators |
| YouTube | Yes | ScrapeCreators |
| TikTok | Yes | ScrapeCreators |
| Instagram | Yes | ScrapeCreators |
| X/Twitter | Yes | ScrapeCreators |

### Per-Project Overrides

For project-specific keys, create `.claude/deep-research.env` in your project root. This takes precedence over the global config.

## Usage

```
/research <topic or question>
```

### Examples

```
/research AI coding assistants market landscape
/research what developers think about Cursor vs Claude Code
/research React state management trends 2026
/research TikTok marketing strategies for SaaS
/research Kubernetes security best practices
```

### Comparative Queries

```
/research React vs Vue vs Svelte
/research Claude vs GPT-4 for code generation
```

The skill automatically detects "vs" queries and searches each side separately before synthesizing a comparison.

## Output

Every research run produces three outputs:

1. **Markdown Report** — `~/Documents/DeepResearch/YYYY-MM-DD-topic.md`
   - Executive Summary with actionable insights
   - Key findings with citations
   - Themed analysis (organized by topic, not by platform)
   - Sentiment & consensus map
   - Source reliability matrix
   - Data collection status

2. **Raw JSON** — `~/Documents/DeepResearch/.raw/YYYY-MM-DD-topic.json`
   - All results with scores, engagement metrics, spam signals
   - Error log, config used, timestamps

3. **PDF Report** — via `/pdf` skill
   - Cover page with confidence badge
   - Executive summary
   - Findings with citations
   - Source matrix

## Scoring Algorithm

```
score = 0.35 * relevance + 0.25 * recency + 0.20 * authority + 0.20 * engagement - spam
```

| Factor | Weight | Description |
|--------|--------|-------------|
| Content Relevance | 0.35 | Query term match + exact phrase bonus |
| Temporal Decay | 0.25 | Exponential: `0.5^(age/half_life)` — configurable half-life (7/15/60 days) |
| Source Authority | 0.20 | Platform x topic matrix (HN=0.9 for tech, TikTok=0.9 for culture) |
| Engagement Quality | 0.20 | Log-normalized against platform norms (resists bot inflation) |
| Spam Penalty | -0.80 max | Bot detection heuristics per platform |

## Self-Correction

When a search returns zero results, the agent doesn't give up:

1. **Broaden** — Remove adjectives and dates
2. **Simplify** — Keep only 2-3 key nouns
3. **Synonym** — Replace jargon with common terms
4. **Split** — Break compound queries into parts

Max 1 retry per source. If still zero, the source is logged and skipped.

## Requirements

- **Claude Code** (CLI, Desktop, or IDE extension)
- **Python 3.8+** (for search scripts)
- **Node.js 18+** (for X/Twitter search only)

## File Structure

```
deep-research-skill/
├── .claude-plugin/
│   └── plugin.json              # Plugin manifest
├── skills/
│   └── deep-research/
│       ├── SKILL.md             # Main skill definition (~400 lines)
│       ├── scripts/
│       │   ├── utils.py         # Shared: env, HTTP retry, JSON output
│       │   ├── search_reddit.py
│       │   ├── search_youtube.py
│       │   ├── search_tiktok.py
│       │   ├── search_instagram.py
│       │   ├── search_hackernews.py
│       │   └── search_x.mjs
│       ├── prompts/
│       │   ├── shared.md        # Schemas, scoring matrix
│       │   ├── scout.md         # Scout agent instructions
│       │   └── search-agent.md  # Sub-agent instructions
│       └── references/
│           └── api-setup.md     # API key setup guide
├── install.sh                   # One-command installer
├── .env.example                 # Template for API keys
├── .gitignore
├── README.md
└── LICENSE                      # MIT
```

## License

MIT License. See [LICENSE](LICENSE) for details.
