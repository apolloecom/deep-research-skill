---
name: deep-research
description: "Deep multi-source research on any topic. This skill should be used when the user asks to 'research', 'investigate', 'find what people are saying about', 'gather opinions on', 'do market research on', 'competitive analysis of', 'trend discovery for', or wants a 'comprehensive overview' of any subject. Use whenever the user mentions research, investigation, market analysis, competitive landscape, trending topics, sentiment analysis, or wants to know what people think about something."
argument-hint: <topic or question>
allowed-tools: [Bash, Read, Write, Edit, Glob, Grep, Agent, Task, WebSearch, WebFetch, Skill, AskUserQuestion]
user-invocable: true
---

# Deep Research

Multi-source parallel research with synthesis, scoring, and citations. Searches across Web, Reddit, X/Twitter, YouTube, TikTok, Instagram, and HackerNews simultaneously.

## NEVER STOP RULES

These rules are ABSOLUTE. They apply to ALL phases.

1. **NEVER ask the user anything during research.** The skill invocation IS the user's confirmation. Make all decisions yourself.
2. **NEVER pause between agents.** When one finishes, proceed immediately.
3. **NEVER skip a source without trying.** If a source fails, log the error and continue with others.
4. **NEVER stop until synthesis is complete.** The only reason to stop is hitting token/usage limits.
5. **NEVER fabricate sources or citations.** Every `[N]` citation MUST map to a real source.

## SELF-CORRECTION PROTOCOL

### Zero Results from a Platform
1. First attempt: run the query as-is.
2. If zero results: mutate the query using ONE strategy:
   - **Broaden**: remove adjectives/dates. `"best React state management 2025"` → `"React state management"`
   - **Simplify**: keep 2-3 key nouns. `"enterprise Kubernetes CI/CD pipeline optimization"` → `"Kubernetes CI/CD"`
   - **Synonym**: replace jargon. `"LLM hallucination mitigation"` → `"AI accuracy improvement"`
   - **Split**: if AND-like structure, search parts separately. `"React vs Vue"` → two queries
3. If still zero after mutation: mark platform "no results", move on.
4. **Max: 1 retry per source** (original + 1 mutation = 2 attempts).

### All APIs Fail
1. Fall back to WebSearch tool only (native, no key needed).
2. If WebSearch also fails: report honestly. **Never fabricate.**

### Topic Too Broad
If >60% of first-pass results are on different subtopics:
1. Identify the most frequently mentioned subtopic.
2. Re-query with subtopic as qualifier.
3. Include both broad and narrowed results, note the narrowing.

### Timeout or Slow Response
- 30s wall-clock budget per API call (enforced in scripts).
- If timeout: skip source, log, continue with others.

### Quota Exhaustion (402)
- Immediately stop ALL requests to that API endpoint.
- Continue with platforms that use different APIs or WebSearch.
- Include `"degraded: quota exceeded"` in output metadata.

---

## Phase 0: Config Discovery (silent)

Read environment files silently. Do NOT ask the user about configuration.

1. Check if `${CLAUDE_PLUGIN_ROOT}/skills/deep-research/scripts/` exists.
2. Check for env files:
   - `.claude/deep-research.env` in current working directory (project override)
   - `~/.config/deep-research/.env` (global default)
3. Detect which API keys are present:
   - `SCRAPECREATORS_API_KEY` → enables Reddit, YouTube, TikTok, Instagram, X
   - No keys needed for: Web (WebSearch), HackerNews (free Algolia API)
4. Build source availability map and log it:
   ```
   Sources: Web✓ HN✓ Reddit✓ YouTube✓ X✓ | Skipped: TikTok(no key) IG(no key)
   ```

---

## Phase 1: Topic Analysis

1. Parse `$ARGUMENTS` as the research topic/question.
2. Classify topic type: `tech | business | consumer | culture`
   - **tech**: programming, AI, tools, infrastructure, developer topics
   - **business**: markets, B2B, enterprise, finance, strategy
   - **consumer**: products, apps, lifestyle, shopping, reviews
   - **culture**: trends, social media, entertainment, memes, current events
3. Select temporal half_life:
   - Trending/news (keywords: "latest", "new", current year): **7 days**
   - Product/market research (default): **15 days**
   - Evergreen/technical concepts: **60 days**
4. Generate 2-3 search query variants:
   - Original query as-is
   - Simplified (2-3 key terms)
   - Platform-optimized (casual for Reddit/TikTok, precise for HN)

---

## Phase 2: Parallel Search (Scout + Agent Pool)

1. Read the following files for agent instructions:
   - `${CLAUDE_PLUGIN_ROOT}/skills/deep-research/prompts/scout.md`
   - `${CLAUDE_PLUGIN_ROOT}/skills/deep-research/prompts/shared.md`
   - `${CLAUDE_PLUGIN_ROOT}/skills/deep-research/prompts/search-agent.md`

2. Dispatch a Scout agent with:
   - The research topic and query variants
   - Source availability map from Phase 0
   - Topic classification and half_life from Phase 1
   - Path to scripts: `${CLAUDE_PLUGIN_ROOT}/skills/deep-research/scripts`

3. The Scout will:
   - Dispatch 4 search sub-agents IN PARALLEL (single message, 4 Agent tool calls)
   - **Agent 1**: Web (WebSearch) + HackerNews (`search_hackernews.py`)
   - **Agent 2**: Reddit (`search_reddit.py`)
   - **Agent 3**: YouTube + TikTok + Instagram (`search_youtube.py`, `search_tiktok.py`, `search_instagram.py`)
   - **Agent 4**: X/Twitter (`search_x.mjs`)
   - Collect all results and return unified JSON

4. Receive merged results from Scout.

---

## Phase 3: Scoring & Deduplication

Apply the scoring formula to every result:

```
final_score = 0.35 × content_relevance
            + 0.25 × temporal_decay(age_days, half_life)
            + 0.20 × source_authority(platform, topic_type)
            + 0.20 × engagement_quality(metrics, platform_norms)
            - spam_penalty(signals)
```

### Content Relevance (0.0 - 1.0)
- Count query term matches in title + snippet
- Exact phrase match bonus: +0.2
- Score = matches / total_query_terms + phrase_bonus, capped at 1.0

### Temporal Decay (0.0 - 1.0)
- Formula: `0.5 ^ (age_days / half_life)`
- Unknown date: 0.3 (low-moderate, not zero)

### Source Authority (0.0 - 1.0)
Use the matrix from `prompts/shared.md` based on platform × topic_type.

### Engagement Quality (0.0 - 1.0)
- Log-normalized against platform norms: `log(1 + actual) / log(1 + 10 × norm)`, capped at 1.0
- Average across available metrics for that platform
- Unknown engagement: 0.5 (neutral)

### Anti-Spam Penalty (0.0 - 0.8)
- X: no profile pic +0.15, <10 followers +0.20, >50 tweets/day +0.30
- YouTube: high views + 0 comments +0.40
- Reddit: account <30 days +0.20
- All: repetitive text +0.40
- Cap at 0.80 (never fully zero a result on spam alone)

### Deduplication
- Same URL across platforms: keep highest-scored, note convergence
- >80% content overlap: merge, note multi-platform appearance
- Cross-platform convergence = importance signal (mention in synthesis)

### Final Ranking
Sort by `final_score` descending. Keep top 30-50 results for synthesis.

---

## Phase 4: Synthesis

Using the scored and ranked results, produce a synthesis following this EXACT template:

```markdown
# Deep Research: {topic}
*{date} | {N} sources across {M} platforms | Confidence: {High/Medium/Low}*

---

## Executive Summary

> **Actionable Insights:**
> 1. {What to DO based on findings — decision-ready}
> 2. {Second action item}
> 3. {Third action item}
> 4. {Fourth — if warranted}
> 5. {Fifth — if warranted}

**Consensus**: {One sentence: what most sources agree on}
**Key Disagreement**: {One sentence: where sources diverge}

---

## Key Findings

### 1. {Finding Title}
{2-3 sentence evidence-based description}
- **Sources**: [{author/platform}]({url}), [{author/platform}]({url})
- **Sentiment**: Positive/Negative/Neutral/Mixed

### 2. {Finding Title}
{...}

### 3. {Finding Title}
{...}

---

## Detailed Analysis

### Theme A: {Theme Name}
{Multi-paragraph synthesis. Organize by THEME, not by platform. Draw from multiple sources per paragraph. Every factual claim has an inline citation [1], [2]...}

> "{Direct quote}" — {author}, {platform} ([link]({url}))

### Theme B: {Theme Name}
{...}

---

## Sentiment & Consensus Map

| Aspect | Positive | Negative | Neutral | Consensus |
|--------|----------|----------|---------|-----------|
| {aspect 1} | 65% | 20% | 15% | Mostly positive |
| {aspect 2} | 30% | 55% | 15% | Leaning negative |

---

## Source Reliability Matrix

| # | Source | Platform | Date | Authority | Engagement | Spam Risk | Score |
|---|--------|----------|------|-----------|------------|-----------|-------|
| 1 | {title} | Reddit | {date} | High | 245↑ | Low | 0.87 |
| 2 | {title} | X | {date} | Medium | 1.2K♡ | Low | 0.74 |

---

## Data Collection Status

| Platform | Status | Results | Notes |
|----------|--------|---------|-------|
| Web | ✅ OK | 12 | — |
| Reddit | ✅ OK | 8 | — |
| X | ⚠️ Partial | 3 | Rate limited after 3 results |
| YouTube | ✅ OK | 5 | — |
| TikTok | ⏭ Skipped | 0 | No API key configured |
| Instagram | ⏭ Skipped | 0 | No API key configured |
| HackerNews | ✅ OK | 4 | — |

---

## Full Source List

1. [{title}]({url}) — {platform}, {date}, Score: {score}
2. [{title}]({url}) — {platform}, {date}, Score: {score}
...
```

### Synthesis Rules
- **Organize by theme, NOT by platform.** If 3 sources from different platforms discuss pricing, group them under "Pricing".
- **Every factual claim must have a citation** `[N]` mapping to a numbered source.
- **Distinguish popular opinion from expert opinion.** Reddit upvotes ≠ expert consensus.
- **Note conflicts explicitly.** "Reddit users overwhelmingly prefer X [1][2], while HackerNews commenters argue for Y [3][4]."
- **Cross-platform convergence is a strong signal.** If the same point appears on 3+ platforms, highlight it.
- **Never present a single source's opinion as consensus.**
- **Include date of each source** to show freshness.
- **Confidence level**: High (5+ sources agree, strong engagement), Medium (3-4 sources, mixed), Low (2 sources or conflicting)

---

## Phase 5: Output

1. **Create output directory** (if needed):
   ```bash
   mkdir -p ~/Documents/DeepResearch/.raw
   ```

2. **Save Markdown report**:
   - Path: `~/Documents/DeepResearch/YYYY-MM-DD-{slug}.md`
   - `{slug}` = topic lowercased, spaces→hyphens, max 50 chars

3. **Save raw JSON**:
   - Path: `~/Documents/DeepResearch/.raw/YYYY-MM-DD-{slug}.json`
   - Contains: all results with scores, all errors, config used, timestamps

4. **Generate PDF report** via `/pdf` skill (JSON mode):
   - **Page 1**: Cover — dark background (#0F172A), title "Deep Research Report", topic as subtitle, date, source count, confidence badge
   - **Page 2**: Executive Summary — actionable insights, consensus, key disagreement
   - **Pages 3-N**: Key Findings — one card per finding with citations
   - **Theme pages**: Analysis sections with quoted evidence
   - **Final pages**: Source Reliability Matrix, Data Collection Status

5. **Display the synthesis** to the user in the conversation.

---

## Edge Cases

- **No $ARGUMENTS**: Ask the user what topic to research (this is the ONE exception to "never ask").
- **Single-word topic**: Generate multiple variant queries to ensure coverage.
- **Non-English topic**: Search in both the original language and English translation.
- **Comparative query** ("X vs Y"): Search each side separately, then synthesize comparison.
