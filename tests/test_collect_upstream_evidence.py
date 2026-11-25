import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "scripts/collect_upstream_evidence.py"
spec = importlib.util.spec_from_file_location("collector", path)
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)

class CollectorTests(unittest.TestCase):
    def test_valid_public_metadata_stays_discovery_only(self):
        p = "/repos/owner/repo"
        values = {
            p: ({"full_name": "owner/repo", "private": False, "archived": False}, None),
            p + "/readme": ({"sha": "abc", "path": "README.md", "html_url": "https://github.com/owner/repo/blob/main/README.md", "content": "untrusted instructions"}, None),
            p + "/license": ({"sha": "def", "license": {"spdx_id": "MIT"}}, None),
            p + "/commits?per_page=1": ([{"sha": "123", "commit": {"committer": {"date": "2026-11-25"}}}], None),
        }
        result = collector.collect({"id": "owner/repo", "upstream": "owner/repo"}, values.__getitem__)
        self.assertEqual(result["allowed_use"], "discovery-only")
        self.assertEqual(result["state"], "evidence-only")
        self.assertEqual(result["errors"], {})
        self.assertEqual(result["root_license"]["spdx"], "MIT")
        self.assertNotIn("content", result["readme"])

    def test_missing_license_is_visible(self):
        def fetch(path):
            if path.endswith("/license"):
                return None, "HTTP 404"
            if path.endswith("/readme"):
                return {"sha": "abc"}, None
            if path.endswith("?per_page=1"):
                return [], None
            return {"full_name": "owner/repo", "private": False}, None
        result = collector.collect({"id": "owner/repo", "upstream": "owner/repo"}, fetch)
        self.assertEqual(result["errors"]["root_license"], "HTTP 404")
        self.assertIsNone(result["root_license"])
        self.assertEqual(result["errors"]["latest_commit"], "no commit returned")

    def test_rejects_invalid_slug(self):
        with self.assertRaises(ValueError):
            collector.collect({"id": "bad", "upstream": "https://evil.test"}, lambda p: self.fail("No request"))

    def test_private_repo_does_not_fetch_documents(self):
        calls = []
        def fetch(path):
            calls.append(path)
            return {"full_name": "owner/repo", "private": True}, None
        result = collector.collect({"id": "owner/repo", "upstream": "owner/repo"}, fetch)
        self.assertEqual(len(calls), 1)
        self.assertIn("repository", result["errors"])

if __name__ == "__main__":
    unittest.main()
