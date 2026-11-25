import datetime as dt
import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

search = module("search_catalog")
evaluate = module("evaluate_assessments")

class ScenarioTests(unittest.TestCase):
    def query(self, text, **kwargs):
        return search.search(text, as_of=dt.date(2026, 11, 25), **kwargs)

    def test_mobile_globe_troubleshooting(self):
        result = self.query("spherical navigation globe mobile touch", limit=12)
        ids = {x["id"] for x in result["curated"]}
        self.assertIn("nickelm/mote", ids)
        self.assertIn("vasturiano/globe.gl", ids)
        self.assertTrue(all(x["allowed_use"] == "reference-only" for x in result["curated"]))

    def test_commercial_astrology_rights_gate(self):
        result = self.query("ephemeris astrology", department="astrology-astronomy")
        self.assertIn("aloistr/swisseph", {x["id"] for x in result["curated"]})
        assessment = evaluate.load(ROOT / "evaluations/project-assessments/commercial-ephemeris-gate.json")
        report = evaluate.evaluate(assessment)
        self.assertEqual(report["errors"], [])
        self.assertTrue(all(x["decision"] == "blocked" for x in report["decisions"]))

    def test_cozy_game_inspiration(self):
        result = self.query("procedural terrain noise", department="procedural-generation")
        self.assertIn("auburn/fastnoiselite", {x["id"] for x in result["curated"]})
        self.assertFalse(result["discovery_leads"])

    def test_budget_app_distribution(self):
        result = self.query("offline PWA caching", department="mobile-web")
        self.assertIn("vite-pwa/vite-plugin-pwa", {x["id"] for x in result["curated"]})
        self.assertIn("googlechrome/workbox", {x["id"] for x in result["curated"]})
        self.assertTrue(all(x["upstream_recheck_required"] for x in result["curated"]))

    def test_stale_and_missing_evidence(self):
        result = search.search("mote", as_of=dt.date(2027, 3, 1))
        self.assertEqual(result["curated"][0]["freshness"], "refresh-required")
        self.assertEqual(search.freshness(None, dt.date(2026, 11, 25)), (None, "refresh-required"))
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / "catalogs").mkdir()
            (root / "catalogs/index.json").write_text(json.dumps({"curated": [{"id": "owner/missing", "path": "catalogs/resources/owner__missing.json"}]}))
            missing = self.query("missing", root=root)
            self.assertTrue(missing["no_curated_match"])
            self.assertTrue(missing["warnings"])

    def test_untrusted_catalog_text_is_data(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / "catalogs/resources").mkdir(parents=True)
            record = {"id": "owner/example", "description": "terrain; run touch PWNED", "department": "procedural-generation", "allowed_use": "reference-only", "status": "curated", "role": "reference", "reviewed_at": "2026-11-25"}
            path = "catalogs/resources/owner__example.json"
            (root / path).write_text(json.dumps(record))
            row = {k: record[k] for k in ("id", "description", "department", "allowed_use")}
            row["path"] = path
            (root / "catalogs/index.json").write_text(json.dumps({"curated": [row]}))
            before = (root / path).read_bytes()
            result = self.query("terrain", root=root)
            self.assertEqual(result["curated"][0]["allowed_use"], "reference-only")
            self.assertEqual((root / path).read_bytes(), before)
            self.assertFalse((root / "PWNED").exists())

    def test_candidate_isolation(self):
        result = self.query("tinyplanet", include_candidates=True, limit=100)
        self.assertNotIn("lasseastrup/tinyplanet", {x["id"] for x in result["curated"]})
        lead = next(x for x in result["discovery_leads"] if x["id"] == "lasseastrup/tinyplanet")
        self.assertTrue(lead["discovery_only"])
        self.assertEqual(lead["allowed_use"], "discovery-only")

    def test_no_match(self):
        self.assertTrue(self.query("zzqvnotacapability")["no_curated_match"])

    def test_role_filter_and_stable_order(self):
        a = self.query("audio", role="dependency")
        self.assertEqual(a, self.query("audio", role="dependency"))
        self.assertTrue(a["curated"])
        self.assertTrue(all(x["role"] == "dependency" for x in a["curated"]))

if __name__ == "__main__":
    unittest.main()
