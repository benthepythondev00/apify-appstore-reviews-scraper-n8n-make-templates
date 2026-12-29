import json
import pathlib
import subprocess
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
SAMPLE_PATH = REPO_ROOT / "examples" / "live-sample-response.json"
EXPECTED_ENDPOINT = (
    "https://api.apify.com/v2/acts/benthepythondev~appstore-reviews-scraper/"
    "run-sync-get-dataset-items?clean=true&format=json"
)

N8N_FILES = (
    "workflows/n8n/appstore-new-reviews-alert.json",
    "workflows/n8n/appstore-1star-bug-triage.json",
    "workflows/n8n/appstore-competitor-review-digest.json",
)
MAKE_FILES = (
    "workflows/make/appstore-new-reviews-alert.blueprint.json",
    "workflows/make/appstore-1star-bug-triage.blueprint.json",
    "workflows/make/appstore-competitor-review-digest.blueprint.json",
)


class TestAppStoreReviewsApifyTemplates(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sample_rows = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))

    def test_sample_response_is_valid_live_data(self) -> None:
        self.assertEqual(len(self.sample_rows), 6)
        review_ids = [r["review_id"] for r in self.sample_rows]
        self.assertIn("14965902272", review_ids)
        self.assertIn("14964817613", review_ids)
        app_ids = {r["app_id"] for r in self.sample_rows}
        self.assertEqual(app_ids, {"1232780281", "618783545"})

    def _run_code_node(self, rel: str, settings: dict, static_data: dict, rows=None):
        wf = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
        code_nodes = [n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.code"]
        self.assertEqual(len(code_nodes), 1, rel)
        js_code = code_nodes[0]["parameters"]["jsCode"]
        set_names = [n["name"] for n in wf["nodes"] if n["type"] == "n8n-nodes-base.set"]
        self.assertEqual(len(set_names), 1, rel)
        harness = (
            "const sample = " + json.dumps(self.sample_rows if rows is None else rows) + ";\n"
            "const settings = " + json.dumps(settings) + ";\n"
            "const staticData = " + json.dumps(static_data) + ";\n"
            "const $input = { all: () => [{ json: sample }] };\n"
            "const $getWorkflowStaticData = (scope) => staticData;\n"
            "const $ = (name) => ({ first: () => ({ json: settings }) });\n"
            "const fn = new Function('$input', '$getWorkflowStaticData', '$', " + json.dumps(js_code) + ");\n"
            "const out = fn($input, $getWorkflowStaticData, $);\n"
            "console.log(JSON.stringify({ out, staticData }));\n"
        )
        proc = subprocess.run(["node", "-e", harness], text=True, capture_output=True, check=True)
        payload = json.loads(proc.stdout)
        return payload["out"], payload["staticData"]

    def test_n8n_workflows_structure(self) -> None:
        for rel in N8N_FILES:
            wf = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
            self.assertIn("name", wf)
            self.assertIn("nodes", wf)
            self.assertIn("connections", wf)
            self.assertFalse(wf["active"])
            http_nodes = [n for n in wf["nodes"] if n["type"] == "n8n-nodes-base.httpRequest"]
            self.assertEqual(len(http_nodes), 1, rel)
            params = http_nodes[0]["parameters"]
            self.assertEqual(params["url"], EXPECTED_ENDPOINT)
            self.assertEqual(params["method"], "POST")
            headers = {h["name"].lower(): h["value"] for h in params["headerParameters"]["parameters"]}
            self.assertIn("APIFY_TOKEN", headers["authorization"])
            self.assertNotIn("apify_api_", json.dumps(wf))

    def test_new_reviews_alert_deduplicates_by_review_id(self) -> None:
        settings = {"appIds": ["1232780281", "618783545"], "stateDays": 90}
        rows, state = self._run_code_node(N8N_FILES[0], settings, {})
        self.assertEqual(len(rows), 6)
        self.assertTrue(all(r["json"]["is_baseline"] for r in rows))
        self.assertEqual(len(state["appstoreReviewsSeen"]), 6)

        baseline_state = {"appstoreReviewsSeen": state["appstoreReviewsSeen"]}
        rows2, _ = self._run_code_node(N8N_FILES[0], settings, baseline_state)
        self.assertEqual(rows2, [])

        new_review = dict(self.sample_rows[0])
        new_review["review_id"] = "99999999999"
        new_review["review_date"] = "2026-12-29T12:00:00Z"
        rows3, _ = self._run_code_node(N8N_FILES[0], settings, baseline_state, rows=self.sample_rows + [new_review])
        self.assertEqual(len(rows3), 1)
        self.assertEqual(rows3[0]["json"]["review_id"], "99999999999")
        self.assertFalse(rows3[0]["json"]["is_baseline"])

    def test_bug_triage_filters_by_rating_and_keywords(self) -> None:
        settings = {"maxRating": 2, "keywords": ["missing", "free"]}
        rows, _ = self._run_code_node(N8N_FILES[1], settings, {})
        self.assertEqual(len(rows), 1)
        digest = rows[0]["json"]
        self.assertEqual(digest["scanned_reviews"], 6)
        self.assertEqual(digest["matched_reviews"], 3)
        self.assertEqual(digest["priority_reviews"][0]["app_id"], "618783545")
        self.assertEqual(digest["priority_reviews"][0]["rating"], 1)

    def test_competitor_digest_groups_by_app(self) -> None:
        settings = {"maxApps": 25}
        rows, _ = self._run_code_node(N8N_FILES[2], settings, {})
        self.assertEqual(len(rows), 2)
        by_app = {r["json"]["app_id"]: r["json"] for r in rows}
        self.assertEqual(by_app["1232780281"]["review_count"], 3)
        self.assertEqual(by_app["618783545"]["review_count"], 3)
        self.assertEqual(by_app["618783545"]["one_star_count"], 1)

    def test_no_results_rows_are_dropped(self) -> None:
        rows, state = self._run_code_node(
            N8N_FILES[0],
            {"stateDays": 90},
            {},
            rows=[{"status": "no_results", "message": "No reviews found"}],
        )
        self.assertEqual(rows, [])
        self.assertEqual(state.get("appstoreReviewsSeen"), {})

        rows_triage, _ = self._run_code_node(
            N8N_FILES[1],
            {"maxRating": 2, "keywords": ["crash"]},
            {},
            rows=[{"error": {"type": "run-failed", "message": "failed"}}],
        )
        self.assertEqual(rows_triage, [])

    def test_make_blueprints_structure(self) -> None:
        for rel in MAKE_FILES:
            bp = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
            self.assertIn("name", bp)
            self.assertIn("flow", bp)
            self.assertGreaterEqual(len(bp["flow"]), 3)
            http_mod = bp["flow"][0]
            self.assertEqual(http_mod["module"], "http:ActionSendData")
            self.assertEqual(http_mod["mapper"]["url"], EXPECTED_ENDPOINT)
            headers = {h["name"].lower(): h["value"] for h in http_mod["mapper"]["headers"]}
            self.assertIn("YOUR_APIFY_TOKEN", headers["authorization"])
            body = json.loads(http_mod["mapper"]["data"])
            self.assertIn("appIds", body)
            self.assertIn("countries", body)


if __name__ == "__main__":
    unittest.main()
