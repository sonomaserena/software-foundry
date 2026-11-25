import datetime as dt
import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("freshness", ROOT / "scripts/check_freshness.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        (self.root / "catalogs/resources").mkdir(parents=True)
        self.path = self.root / "catalogs/resources/a__b.json"
        self.record = {"id":"a/b","department":"data-apis","description":"Example","status":"curated",
                       "allowed_use":"reference-only","reviewed_at":"2026-11-25",
                       "maintenance":{"archived":False,"branch":"main","last_observed_commit":"old"},
                       "evidence":[{"kind":"readme","sha":"read"},{"kind":"license","sha":"lic"}]}
        row = {k:self.record[k] for k in ("id","department","description","allowed_use")}
        row["path"] = "catalogs/resources/a__b.json"
        (self.root / "catalogs/index.json").write_text(json.dumps({"curated":[row]}))
        self.write()
    def write(self):
        self.path.write_text(json.dumps(self.record))
    def run_report(self, days=0, snapshot=None):
        return m.report(self.root, dt.date(2026,11,25)+dt.timedelta(days=days), snapshot)
    def test_boundary(self):
        self.assertEqual(self.run_report(90)["refresh_required"],0)
        self.assertEqual(self.run_report(91)["refresh_required"],1)
    def test_unknown_and_future_dates(self):
        self.record["reviewed_at"] = None
        self.write()
        self.assertEqual(self.run_report()["refresh_required"],1)
        self.record["reviewed_at"] = "2026-11-26"
        self.write()
        self.assertIn("review-date-future", self.run_report()["entries"][0]["flags"])
    def test_changed_license_and_archive(self):
        snap = {"generated_at":"2026-11-26T00:00:00Z","records":[{"id":"a/b","errors":{},
                "repository":{"full_name":"a/b","archived":True,"default_branch":"main"},
                "latest_commit":{"sha":"old"},"readme":{"sha":"read"},"root_license":{"sha":"new"}}]}
        before = self.path.read_bytes()
        result = self.run_report(1,snap)
        self.assertIn("license-hash-changed",result["entries"][0]["flags"])
        self.assertIn("archived-changed",result["entries"][0]["flags"])
        self.assertEqual(before,self.path.read_bytes())
    def test_old_snapshot_not_clearance(self):
        result = self.run_report(1,{"generated_at":"2026-11-25T23:00:00Z","records":[]})
        self.assertEqual(result["entries"][0]["metadata"],"not-comparable")
        self.assertTrue(result["entries"][0]["upstream_recheck_required"])
    def test_missing_record(self):
        self.path.unlink()
        result = self.run_report()
        self.assertEqual(result["status"],"failed")
        self.assertEqual(result["refresh_required"],1)
    def test_missing_metadata(self):
        result = self.run_report(1,{"generated_at":"2026-11-26T00:00:00Z","records":[]})
        self.assertIn("metadata-incomplete",result["entries"][0]["flags"])
    def test_actual_inventory(self):
        result = m.report(ROOT,dt.date(2026,11,25))
        self.assertEqual(result["status"],"passed")
        self.assertGreaterEqual(result["records_checked"],100)
        self.assertTrue(all(e["upstream_recheck_required"] for e in result["entries"]))

if __name__ == "__main__":
    unittest.main()
