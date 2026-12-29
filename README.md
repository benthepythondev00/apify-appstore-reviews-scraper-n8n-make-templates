# App Store Reviews Scraper n8n & Make.com Workflow Templates (MIT) for Apify

**Ready-to-import n8n workflows, Make.com blueprints, and zero-dependency curl / Node.js / Python quickstarts** for [App Store Reviews Scraper - iOS & macOS Reviews](https://apify.com/benthepythondev/appstore-reviews-scraper) on Apify.

Monitor Apple App Store customer reviews across 48 country storefronts on a schedule with `review_id` deduplication, 1-star and 2-star release regression triage, and multi-app competitor review digests. No Apple Developer login, browser automation, or App Store Connect key required.

## Quick Answer

| Attribute | Value |
|---|---|
| Apify Actor | [benthepythondev/appstore-reviews-scraper](https://apify.com/benthepythondev/appstore-reviews-scraper) |
| Sync REST Endpoint | `POST https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/run-sync-get-dataset-items?clean=true&format=json` |
| Templates Included | 3 n8n JSON workflows + 3 Make.com JSON blueprints + curl, Node.js, and Python quickstarts |
| Pricing on Apify (verified 2026-12-29) | Pay-per-event: `$0.002`/review (`$2.00`/1,000) on Free plan down to `$0.0014`/review on Diamond, plus `$0.00005`/GB Actor start |
| Companion MIT MCP Wrapper | [apify-appstore-reviews-scraper-mcp](https://github.com/benthepythondev00/apify-appstore-reviews-scraper-mcp) |
| License | MIT |

## Included Workflows

| Use Case | n8n Workflow | Make.com Blueprint | What It Does |
|---|---|---|---|
| New Reviews Alert | [`appstore-new-reviews-alert.json`](workflows/n8n/appstore-new-reviews-alert.json) | [`appstore-new-reviews-alert.blueprint.json`](workflows/make/appstore-new-reviews-alert.blueprint.json) | Polls an app watchlist every 6 hours, deduplicates by `review_id` in n8n static data, and outputs only newly posted reviews for Slack, Teams, or Google Sheets. |
| 1-Star & 2-Star Bug Triage | [`appstore-1star-bug-triage.json`](workflows/n8n/appstore-1star-bug-triage.json) | [`appstore-1star-bug-triage.blueprint.json`](workflows/make/appstore-1star-bug-triage.blueprint.json) | Fetches low-rating reviews (`minRating: 1`, `maxRating: 2`), matches configurable bug/crash keywords, and returns a version-grouped triage digest. |
| Competitor Review Digest | [`appstore-competitor-review-digest.json`](workflows/n8n/appstore-competitor-review-digest.json) | [`appstore-competitor-review-digest.blueprint.json`](workflows/make/appstore-competitor-review-digest.blueprint.json) | Polls multiple competitor `appIds` across storefronts and computes per-app review count, average sample rating, 1-star share, and latest review metadata. |

## How to Import in n8n (2 Minutes)

1. Open your n8n instance, create a new workflow, and choose **Import from File** (or paste the raw JSON from `workflows/n8n/`).
2. Set the environment variable `APIFY_TOKEN` in n8n (create a token at [Apify Console Integrations](https://console.apify.com/settings/integrations)).
3. Edit the **Set** node (`appIds`, `countries`, `maxReviews`, `minRating`, `maxRating`, or `keywords`) to match your app watchlist.
4. Connect your preferred destination node (Slack, Microsoft Teams, Linear, Jira, Google Sheets, Notion, or Webhook) to the Code node output, run once to verify, and activate the workflow.

## How to Import in Make.com (2 Minutes)

1. In Make.com, open **Scenarios -> Create a new scenario -> More (...) -> Import Blueprint**.
2. Upload one of the `.blueprint.json` files from `workflows/make/`.
3. Open Module 1 (**HTTP - Make a request**), replace `{{YOUR_APIFY_TOKEN}}` in the `Authorization` header with your Apify API token, and adjust the JSON body (`appIds`, `countries`, `maxReviews`).
4. Attach your downstream app module (Slack, Google Sheets, Airtable, Jira, or Email) after Module 3 (**Set Multiple Variables**) and set your schedule.

## Copy-Paste API Quickstarts

### curl

```bash
export APIFY_TOKEN="YOUR_APIFY_TOKEN"
curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/run-sync-get-dataset-items?clean=true&format=json" \
  -H "Authorization: Bearer ${APIFY_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"appIds":["1232780281","618783545"],"countries":["us"],"maxReviews":3,"sortBy":"mostRecent"}'
```

Ready-to-run scripts are also in [`examples/curl_quickstart.sh`](examples/curl_quickstart.sh), [`examples/fetch_appstore_reviews.mjs`](examples/fetch_appstore_reviews.mjs), and [`examples/fetch_appstore_reviews.py`](examples/fetch_appstore_reviews.py).

## Live Sample Output

Verified live output from Apify run `J75OcufzjwP3O8m6d` (build `1.0.49`, dataset `Nipunply1TiBZdOJ9`, executed `2026-12-29` for `appIds: ["1232780281", "618783545"]`, `countries: ["us"]`, `maxReviews: 3`, `sortBy: "mostRecent"`). Full 6-row JSON is in [`examples/live-sample-response.json`](examples/live-sample-response.json).

```json
{
  "review_id": "14964817613",
  "app_id": "618783545",
  "app_name": "Slack",
  "author_name": "CoreyHarrison out of bounds",
  "rating": 1,
  "title": "Channel title bar missing in one workspace on iPhone",
  "content": "On my iPhone, the channel title bar at the top of the screen is missing in one workspace only, my work workspace.",
  "version": "26.12.30",
  "vote_count": 0,
  "vote_sum": 0,
  "is_edited": false,
  "country": "US",
  "review_date": "2026-12-27T13:07:11Z",
  "updated_date": "2026-12-27T13:07:11Z",
  "app_url": "https://apps.apple.com/us/app/slack/id618783545?uo=4",
  "average_user_rating": 4.1539,
  "user_rating_count": 57448
}
```

## Pricing on Apify

Live pay-per-event pricing verified against the Apify API on `2026-12-29` (reviews outside `minRating`/`maxRating` or already seen in `monitorMode` are not saved and not charged):

| Apify Plan | Per Saved Review | Per 1,000 Reviews | Actor Start (per GB) |
|---|---|---|---|
| Free | `$0.002` | `$2.00` | `$0.00005` |
| Bronze | `$0.0018` | `$1.80` | `$0.000045` |
| Silver | `$0.0017` | `$1.70` | `$0.0000425` |
| Gold | `$0.0016` | `$1.60` | `$0.00004` |
| Platinum | `$0.0015` | `$1.50` | `$0.0000375` |
| Diamond | `$0.0014` | `$1.40` | `$0.000035` |

## Testing

Run the offline template validation and n8n Code-node execution suite locally (requires Python 3.10+ and Node.js 18+):

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## FAQ

**How does n8n avoid sending duplicate review alerts on scheduled runs?**
`appstore-new-reviews-alert.json` stores each seen `review_id` and timestamp in `$getWorkflowStaticData('global')` and prunes entries older than `stateDays` (default 90 days). Only unseen reviews are emitted downstream. You can also set `monitorMode: true` in the Actor payload so Apify only saves and charges for brand-new reviews.

**Can I pass full Apple App Store URLs instead of numeric app IDs?**
Yes. Replace `appIds` with `appUrls` (for example `["https://apps.apple.com/us/app/slack/id618783545"]`) in the Set node or Make.com HTTP module body.

**Do I need an Apify custom node in n8n?**
No. Every workflow uses n8n's built-in **HTTP Request** and **Code** nodes, so it works on self-hosted n8n and n8n Cloud without installing community packages.

## License

MIT. See [`LICENSE`](LICENSE).
