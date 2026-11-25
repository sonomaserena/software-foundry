#!/usr/bin/env python3
"""Offline Foundry inventory integrity audit. No upstream requests or execution."""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def audit(root):
    index = load(root / "catalogs/index.json")
    queue = load(root / index["candidate_queue"])
    schema = load(root / "schemas/resource.schema.json")
    errors = []
    def check(ok, msg):
        if not ok:
            errors.append(msg)
    def validate(v, label):
        # Implements the checks in the current Foundry v1 schema, including conditional constraints.
        for k in schema["required"]:
            check(k in v, f"{label}: missing {k}")
        for k, prop in schema["properties"].items():
            if k not in v:
                continue
            value = v[k]
            types = prop.get("type", [])
            if isinstance(types, str):
                types = [types]
            types_map = {"string": str, "null": type(None), "object": dict, "array": list}
            if types:
                check(any(isinstance(value, types_map[t]) for t in types), f"{label}: {k} type")
            if "enum" in prop:
                check(value in prop["enum"], f"{label}: {k} enum")
            if "pattern" in prop:
                check(isinstance(value, str) and re.fullmatch(prop["pattern"], value) is not None, f"{label}: {k} pattern")
            if prop.get("format") == "date" and value is not None:
                try:
                    check(datetime.date.fromisoformat(value).isoformat() == value, f"{label}: date format")
                except (TypeError, ValueError):
                    check(False, f"{label}: invalid date")
        for n, e in enumerate(v.get("evidence") or []):
            check(isinstance(e, dict), f"{label}: evidence {n} shape")
            if isinstance(e, dict):
                for k in ("url", "kind"):
                    check(isinstance(e.get(k), str) and bool(e[k]), f"{label}: evidence {n} missing {k}")
                for k in ("sha", "observation"):
                    if k in e:
                        check(isinstance(e[k], str), f"{label}: evidence {n} {k} type")
        if v.get("status") == "curated":
            check(isinstance(v.get("description"), str) and bool(v["description"].strip()), f"{label}: description")
            check(isinstance(v.get("reviewed_at"), str), f"{label}: review date")
            for k in ("license", "maintenance", "security"):
                check(isinstance(v.get(k), dict), f"{label}: missing {k} object")
            check(len(v.get("evidence") or []) >= 2, f"{label}: insufficient evidence")
            check(v.get("allowed_use") in ("reference-only", "integration-candidate", "project-tested"), f"{label}: use gate")
            check({"readme", "license", "maintenance", "repository"}.issubset({e.get("kind") for e in v.get("evidence", []) if isinstance(e, dict)}), f"{label}: evidence categories")
        elif v.get("status") == "candidate":
            check(v.get("allowed_use") == "discovery-only", f"{label}: candidate use gate")
    rows = index["curated"]
    ids = [x["id"] for x in rows] + [x["id"] for x in queue]
    check(len(ids) == len(set(ids)), "Duplicate inventory ID")
    check(len(rows) >= index["target"]["minimum"] and len(rows) <= index["target"]["maximum"], "Reviewed count outside target")
    departments = collections.Counter()
    permissions = collections.Counter()
    listed = set()
    records_read = 0
    for row in rows:
        label = row["id"]
        path = root / row["path"]
        expected = root / "catalogs/resources" / (label.replace("/", "__") + ".json")
        check(path == expected, f"{label}: noncanonical path")
        if path != expected:
            continue
        listed.add(path)
        try:
            v = load(path)
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: unreadable record: {exc}")
            continue
        records_read += 1
        validate(v, label)
        check(v.get("status") == "curated", f"{label}: not curated")
        for k in ("id", "department", "description", "allowed_use"):
            check(v.get(k) == row.get(k), f"{label}: index {k} mismatch")
        check(v.get("upstream", "").lower() == label, f"{label}: upstream identity")
        departments[v.get("department")] += 1
        permissions[v.get("allowed_use")] += 1
    for v in queue:
        validate(v, v["id"])
        check(v.get("status") == "candidate", f"{v['id']}: queue status")
    actual = set((root / "catalogs/resources").glob("*.json"))
    check(listed == actual, "Indexed paths differ from resource directory")
    check(set(departments) == set(index["departments"]), "Department coverage incomplete")
    return {"status": "passed" if not errors else "failed", "reviewed": len(rows), "records_read": records_read,
            "pending": len(queue), "unique_ids": len(set(ids)), "duplicate_ids": len(ids)-len(set(ids)),
            "department_counts": dict(sorted(departments.items())), "allowed_use_counts": dict(permissions),
            "errors": errors, "scope": "Offline schema-v1 field/conditional checks, index reconciliation, path and evidence presence; not independent upstream verification or security audit."}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=pathlib.Path)
    args = p.parse_args()
    report = audit(ROOT)
    payload = json.dumps(report, indent=2) + "\n"
    print(payload)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    return 0 if report["status"] == "passed" else 1

if __name__ == "__main__":
    sys.exit(main())
