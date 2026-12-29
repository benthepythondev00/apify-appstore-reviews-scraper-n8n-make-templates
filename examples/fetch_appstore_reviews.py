#!/usr/bin/env python3
"""Zero-dependency Python (>= 3.10) quickstart for benthepythondev/appstore-reviews-scraper on Apify.

Usage:
    APIFY_TOKEN=... python3 examples/fetch_appstore_reviews.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

URL = (
    "https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/"
    "run-sync-get-dataset-items?clean=true&format=json"
)


def main() -> int:
    token = (os.environ.get("APIFY_TOKEN") or "").strip()
    if not token:
        print("Set APIFY_TOKEN from https://console.apify.com/settings/integrations", file=sys.stderr)
        return 1
    payload = {
        "appIds": ["1232780281", "618783545"],
        "countries": ["us"],
        "maxReviews": 5,
        "sortBy": "mostRecent",
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            rows = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(f"Apify HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}", file=sys.stderr)
        return 1
    print(f"Fetched {len(rows)} reviews:")
    for r in rows:
        print(f"- [{r.get('country')}] {r.get('app_name')} v{r.get('version')} ({r.get('rating')}*) {r.get('title')} ({r.get('review_date')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
