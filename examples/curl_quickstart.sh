#!/usr/bin/env bash
set -euo pipefail

: "${APIFY_TOKEN:?Set APIFY_TOKEN from https://console.apify.com/settings/integrations}"

curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/run-sync-get-dataset-items?clean=true&format=json" \
  -H "Authorization: Bearer ${APIFY_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "appIds": ["1232780281", "618783545"],
    "countries": ["us"],
    "maxReviews": 5,
    "sortBy": "mostRecent"
  }'
