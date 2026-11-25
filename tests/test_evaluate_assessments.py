import importlib.util
import pathlib
import unittest

path = pathlib.Path(__file__).resolve().parents[1] / "scripts/evaluate_assessments.py"
spec = importlib.util.spec_from_file_location("assessments", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class GateTests(unittest.TestCase):
    def setUp(self):
        self.gates = {k: {"status": "pass"} for k in mod.GATES}
        self.ratings = {k: {"score": 5, "applicability": "applicable"} for k in mod.DIMENSIONS}

    def test_rights_failure_overrides_perfect_score(self):
        self.gates["rights"]["status"] = "fail"
        self.assertEqual(mod.aggregate(self.ratings)["mean"], 5)
        self.assertEqual(mod.decide(self.gates, "integration", "integration-candidate", True), "blocked")

    def test_reference_only_never_promotes(self):
        self.assertEqual(mod.decide(self.gates, "integration", "reference-only", True), "blocked")

    def test_unknown_security_defers_integration(self):
        self.gates["security"]["status"] = "unknown"
        self.assertEqual(mod.decide(self.gates, "integration", "integration-candidate", True), "deferred")
        self.assertEqual(mod.decide(self.gates, "reference", "reference-only", False), "reference-only")

    def test_stale_reference_defers(self):
        self.gates["freshness"]["status"] = "unknown"
        self.assertEqual(mod.decide(self.gates, "reference", "reference-only", False), "deferred")

    def test_unverified_client_defers(self):
        self.assertEqual(mod.decide(self.gates, "integration", "integration-candidate", False), "deferred")

    def test_unknown_not_averaged(self):
        self.ratings["cost"]["score"] = None
        self.assertIsNone(mod.aggregate(self.ratings))
        self.ratings["cost"]["applicability"] = "not-applicable"
        self.assertEqual(mod.aggregate(self.ratings)["denominator"], 6)

    def test_all_gates_pass_is_not_execution(self):
        self.assertEqual(mod.decide(self.gates, "integration", "integration-candidate", True), "eligible-for-consideration")

    def test_discovery_candidate_not_reference(self):
        self.assertEqual(mod.decide(self.gates, "reference", "discovery-only", False), "deferred")

if __name__ == "__main__":
    unittest.main()
