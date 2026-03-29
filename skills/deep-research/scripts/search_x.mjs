#!/usr/bin/env node
/**
 * Search X/Twitter via ScrapeCreators API.
 * Falls back to skip JSON if no API key is set.
 */

import https from "https";
import { readFileSync, existsSync } from "fs";
import { join } from "path";

// --- Env loading ---
function loadEnv() {
  const paths = [
    join(process.cwd(), ".claude", "deep-research.env"),
    join(process.env.HOME || "", ".config", "deep-research", ".env"),
  ];
  for (const p of paths) {
    if (existsSync(p)) {
      const lines = readFileSync(p, "utf-8").split("\n");
      for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed && !trimmed.startsWith("#") && trimmed.includes("=")) {
          const idx = trimmed.indexOf("=");
          const key = trimmed.slice(0, idx).trim();
          const val = trimmed.slice(idx + 1).trim();
          if (!process.env[key]) process.env[key] = val;
        }
      }
    }
  }
}

function outputJson(data) {
  console.log(JSON.stringify(data, null, 2));
  process.exit(0);
}

function outputSkip(reason) {
  outputJson({ skipped: true, reason });
}

function fetchJson(url, headers = {}) {
  return new Promise((resolve) => {
    const req = https.get(url, { headers, timeout: 15000 }, (res) => {
      let body = "";
      res.on("data", (chunk) => (body += chunk));
      res.on("end", () => {
        if (res.statusCode >= 400) {
          resolve({
            ok: false,
            status: res.statusCode,
            reason: `HTTP ${res.statusCode}`,
            retryable: [429, 502, 503, 504].includes(res.statusCode),
          });
          return;
        }
        try {
          resolve({ ok: true, status: res.statusCode, data: JSON.parse(body) });
        } catch {
          resolve({ ok: true, status: res.statusCode, data: body });
        }
      });
    });
    req.on("error", (e) => {
      resolve({ ok: false, status: null, reason: e.message, retryable: true });
    });
    req.on("timeout", () => {
      req.destroy();
      resolve({ ok: false, status: null, reason: "Timeout after 15s", retryable: true });
    });
  });
}

// --- Main ---
async function main() {
  const args = process.argv.slice(2);
  const query = args[0];
  if (!query) {
    console.error("Usage: search_x.mjs <query> [--count N]");
    process.exit(1);
  }

  let count = 20;
  const countIdx = args.indexOf("--count");
  if (countIdx !== -1 && args[countIdx + 1]) {
    count = parseInt(args[countIdx + 1], 10) || 20;
  }

  loadEnv();
  const apiKey = process.env.SCRAPECREATORS_API_KEY;
  if (!apiKey) {
    outputSkip("SCRAPECREATORS_API_KEY not set. Skipping X/Twitter.");
  }

  const params = new URLSearchParams({ query, limit: String(count) });
  const url = `https://api.scrapecreators.com/v2/x/search?${params}`;

  const resp = await fetchJson(url, { "x-api-key": apiKey });

  if (!resp.ok) {
    outputJson({
      source: "x",
      results: [],
      errors: [{ platform: "x", code: resp.status, reason: resp.reason, retryable: resp.retryable }],
    });
  }

  const data = resp.data;
  const tweets = Array.isArray(data) ? data : data?.data || data?.tweets || data?.results || [];

  const results = tweets.slice(0, count).map((tweet) => ({
    platform: "x",
    title: (tweet.text || tweet.full_text || "").slice(0, 100),
    url: tweet.url || tweet.tweet_url || (tweet.id ? `https://x.com/i/status/${tweet.id}` : ""),
    author: tweet.username || tweet.user?.screen_name || tweet.author || "",
    date: tweet.created_at || tweet.timestamp || "",
    content_snippet: (tweet.text || tweet.full_text || "").slice(0, 500),
    engagement: {
      likes: tweet.like_count || tweet.likes || tweet.favorite_count || 0,
      comments: tweet.reply_count || tweet.replies || 0,
      views: tweet.view_count || tweet.views || null,
      shares: tweet.retweet_count || tweet.retweets || 0,
    },
    spam_signals: {
      account_age_days: null,
      has_profile_pic: tweet.user?.profile_image_url ? true : null,
      follower_count: tweet.user?.followers_count || tweet.author_followers || null,
      is_repetitive_text: false,
    },
  }));

  outputJson({ source: "x", results, errors: [] });
}

main().catch((e) => {
  outputJson({
    source: "x",
    results: [],
    errors: [{ platform: "x", code: null, reason: e.message, retryable: false }],
  });
});
