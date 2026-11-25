#!/usr/bin/env python3
"""Phase 03 assessment decision checks; no network or execution of upstream code."""
import json
import pathlib
import statistics
import sys
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATES = ("identity", "rights", "security", "relevance", "project_fit", "freshness", "authority")
DIMENSIONS = ("capability", "documentation", "maintenance", "integration_burden",
              "device_performance", "cost", "operational_risk")

def decide(gates, requested_use, allowed_use, project_verified):
    if requested_use not in ("discovery", "reference", "integration"):
        raise ValueError("invalid intended use")
    if any(gates[k]["status"] == "fail" for k in GATES):
        return "blocked"
    if requested_use == "discovery":
        return "discovery-only"
    if requested_use == "integration":
        if allowed_use not in ("integration-candidate", "project-tested"):
            return "blocked"
        if not project_verified or any(gates[k]["status"] != "pass" for k in GATES):
            return "deferred"
        return "eligible-for-consideration"
    if allowed_use == "discovery-only":
        return "deferred"
    if any(gates[k]["status"] != "pass" for k in ("identity", "relevance", "freshness", "authority")):
        return "deferred"
    return "reference-only"

def aggregate(ratings):
    applicable = [ratings[k]["score"] for k in DIMENSIONS if ratings[k]["applicability"] == "applicable"]
    if not applicable or None in applicable:
        return None
    return {"mean": statistics.mean(applicable), "denominator": len(applicable),
            "dimensions": [k for k in DIMENSIONS if ratings[k]["applicability"] == "applicable"]}

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def evaluate(assessment, root=ROOT):
    errors, decisions = [], []
    def require(ok, message):
        if not ok:
            errors.append(message)
    require(assessment["dimensions"] == list(DIMENSIONS), "dimensions inconsistent")
    require(assessment["scope"] in ("illustrative", "live"), "invalid scope")
    date.fromisoformat(assessment["assessment_date"])
    p = assessment["project"]
    if p["verified"]:
        require(bool(p["revision"] and p["sources"]), "verified project missing sources/revision")
    if assessment["scope"] == "illustrative":
        require(not p["verified"], "illustrative case cannot assert verified client")
    for c in assessment["candidates"]:
        rid = c["resource_id"]
        expected_path = "catalogs/resources/" + rid.replace("/", "__") + ".json"
        require(c["record_path"] == expected_path, rid + ": invalid canonical path")
        if c["record_path"] != expected_path:
            continue
        record = load(root / expected_path)
        require(record["id"] == rid and record["role"] == c["role"], rid + ": record mismatch")
        require(record["status"] == "curated", rid + ": record not curated")
        gates, ratings = c["gates"], c["ratings"]
        require(set(gates) == set(GATES), rid + ": gate coverage")
        require(set(ratings) == set(DIMENSIONS), rid + ": dimension coverage")
        for key in GATES:
            g = gates[key]
            require(g["status"] in ("pass", "fail", "unknown", "not-applicable"), rid + ": bad gate " + key)
            require(bool(g["reason"].strip()), rid + ": missing gate reason " + key)
            if g["status"] in ("pass", "fail"):
                require(bool(g["evidence"]), rid + ": no gate evidence " + key)
        for key in DIMENSIONS:
            v = ratings[key]
            require(v["applicability"] in ("applicable", "not-applicable"), rid + ": bad applicability " + key)
            require(bool(v["reason"].strip()), rid + ": missing rating reason " + key)
            n = v["score"]
            if n is not None:
                require(type(n) is int and 0 <= n <= 5 and bool(v["evidence"]), rid + ": invalid/unsupported score " + key)
                require(v["applicability"] == "applicable", rid + ": score on N/A dimension " + key)
        # Evidence references are links, not independently reverified claims.
        for item in list(gates.values()) + list(ratings.values()):
            for link in item["evidence"]:
                require(link == expected_path or any(e["url"] == link for e in record["evidence"]),
                        rid + ": evidence outside stored record")
        decision = decide(gates, assessment["requested_use"], record["allowed_use"], p["verified"])
        require(decision == c["expected_decision"], rid + ": unexpected decision")
        decisions.append({"id": rid, "decision": decision, "aggregate": aggregate(ratings)})
    require(bool(assessment["recommendation"]["next_checks"] and assessment["recommendation"]["validation"]),
            "missing next checks or validation")
    return {"assessment": assessment["assessment_id"], "decisions": decisions, "errors": errors}

def main():
    reports = [evaluate(load(p)) for p in sorted((ROOT / "evaluations/project-assessments").glob("*.json"))]
    result = {"status": "passed" if reports and not any(x["errors"] for x in reports) else "failed",
              "assessments": reports, "scope": "Offline fixture consistency and gate logic; not client tests, live upstream verification or security clearance."}
    print(json.dumps(result, indent=2))
    if len(sys.argv) == 3 and sys.argv[1] == "--output":
        (ROOT / sys.argv[2]).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return int(result["status"] != "passed")

if __name__ == "__main__":
    sys.exit(main())
