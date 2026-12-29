#!/usr/bin/env node
/**
 * Zero-dependency Node.js (>= 18) quickstart for benthepythondev/appstore-reviews-scraper on Apify.
 * Usage: APIFY_TOKEN=... node examples/fetch_appstore_reviews.mjs
 */

const token = (process.env.APIFY_TOKEN || "").trim();
if (!token) {
  console.error("Set APIFY_TOKEN from https://console.apify.com/settings/integrations");
  process.exit(1);
}

const url =
  "https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/run-sync-get-dataset-items?clean=true&format=json";

const payload = {
  appIds: ["1232780281", "618783545"],
  countries: ["us"],
  maxReviews: 5,
  sortBy: "mostRecent",
};

const response = await fetch(url, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify(payload),
});

if (!response.ok) {
  console.error(`Apify HTTP ${response.status}: ${(await response.text()).slice(0, 300)}`);
  process.exit(1);
}

const rows = await response.json();
console.log(`Fetched ${rows.length} reviews:`);
for (const r of rows) {
  console.log(`- [${r.country}] ${r.app_name} v${r.version} (${r.rating}*) ${r.title} (${r.review_date})`);
}
