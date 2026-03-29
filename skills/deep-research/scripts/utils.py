"""
Deep Research - Shared Utilities
Stdlib only (no pip dependencies). Works on any machine with Python 3.
"""

import urllib.request
import urllib.error
import urllib.parse
import json
import os
import sys
import time


# === Error Classification ===
RETRYABLE_CODES = {429, 502, 503, 504}
NON_RETRYABLE_CODES = {401, 402, 403, 404}


def load_env():
    """Load .env files: project-level first, then global.
    Uses setdefault so project-level values take precedence."""
    paths = [
        os.path.join(os.getcwd(), ".claude", "deep-research.env"),
        os.path.expanduser("~/.config/deep-research/.env"),
    ]
    for path in paths:
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, _, val = line.partition("=")
                        os.environ.setdefault(key.strip(), val.strip())


def output_json(data):
    """Print JSON to stdout and exit 0."""
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(0)


def output_skip(reason):
    """Print skip JSON and exit 0 (not an error)."""
    output_json({"skipped": True, "reason": reason})


def safe_request(url, headers=None, params=None, max_retries=2, timeout=15):
    """
    HTTP request with retry logic and error classification.

    Returns:
      Success: {"ok": True, "status": 200, "data": <parsed JSON or text>}
      Failure: {"ok": False, "status": N|None, "reason": "...", "retryable": bool}

    Retry strategy:
      - 429/502/503/504: exponential backoff (1s, 3s, 9s), respects Retry-After
      - 401/402/403/404: NEVER retry, return immediately
      - Network/timeout: retry once at 1s
    """
    if headers is None:
        headers = {}
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"

    attempts = 0
    last_error = None

    while attempts <= max_retries:
        attempts += 1
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode("utf-8")
                try:
                    data = json.loads(body)
                except json.JSONDecodeError:
                    data = body
                return {"ok": True, "status": resp.status, "data": data}

        except urllib.error.HTTPError as e:
            if e.code in NON_RETRYABLE_CODES:
                reasons = {
                    401: "Auth failed. Check API key.",
                    402: "Quota exhausted. Upgrade plan or wait.",
                    403: "Access forbidden. Check permissions.",
                    404: "Endpoint not found. Check URL.",
                }
                return {
                    "ok": False,
                    "status": e.code,
                    "reason": reasons.get(e.code, f"HTTP {e.code}"),
                    "retryable": False,
                }

            if e.code in RETRYABLE_CODES and attempts <= max_retries:
                backoff = [1, 3, 9][min(attempts - 1, 2)]
                retry_after = e.headers.get("Retry-After")
                if retry_after and retry_after.isdigit():
                    backoff = min(int(retry_after), 10)
                time.sleep(backoff)
                last_error = f"HTTP {e.code}"
                continue
            last_error = f"HTTP {e.code}"

        except (urllib.error.URLError, TimeoutError) as e:
            last_error = f"Network: {str(e)[:100]}"
            if attempts <= max_retries:
                time.sleep(1)
                continue

    return {
        "ok": False,
        "status": None,
        "reason": last_error or "Unknown error",
        "retryable": True,
    }


def get_env_key(key_name):
    """Get an environment variable, returning None if not set."""
    return os.environ.get(key_name)


def require_key(key_name, platform_name):
    """Check for required API key. Calls output_skip if missing."""
    val = get_env_key(key_name)
    if not val:
        output_skip(f"{key_name} not set. Skipping {platform_name}.")
    return val
