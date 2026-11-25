#!/usr/bin/env python3
"""Read-only lexical retrieval over the Foundry's canonical inventory."""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ALIASES = (
    "sphere spherical planet planetary globe radial",
    "touch gesture gestures mobile iphone ios",
    "navigation pathfinding movement orientation",
    "map mapping marker markers projection geographic",
    "astrology astrological ephemeris celestial astronomy astronomical",
    "weather forecast forecasts meteorological",
    "offline pwa caching cache service-worker",
    "audio sound music soundtrack ambient",
    "animation animations motion tween",
    "performance optimization benchmark profiling",
    "security vulnerability vulnerabilities scanner",
    "accessibility accessible aria keyboard",
    "payment payments checkout subscription",
    "database storage persistence saves indexeddb",
    "agent agents mcp orchestration",
)
STOP = set("a an the to for of and or in on with how can i my is use using want need".split())
ID = re.compile(r"^[a-z0-9_.-]+/[a-z0-9_.-]+$")

def words(value):
    return set(re.findall(r"[a-z0-9]+", str(value).lower())) - STOP

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def freshness(value, as_of):
    try:
        age = (as_of - dt.date.fromisoformat(value)).days
    except (ValueError, TypeError):
        return None, "refresh-required"
    return age, "refresh-required" if age > 90 or age < 0 else "within-window"

def search(query, root=ROOT, limit=8, department=None, role=None,
           include_candidates=False, as_of=None):
    as_of = as_of or dt.datetime.now(dt.timezone.utc).date()
    index = load(root / "catalogs/index.json")
    terms = words(query)
    if not terms or limit < 1 or limit > 100:
        raise ValueError("query must contain search terms; limit must be 1–100")
    expanded = set()
    for group in ALIASES:
        group_words = words(group)
        if terms & group_words:
            expanded |= group_words
    expanded -= terms
    warnings = []
    def hit(record, path, candidate=False):
        if department and record.get("department") != department:
            return None
        if role and record.get("role") != role:
            return None
        primary = words(record["id"]) | words(record.get("description", ""))
        secondary = words(record.get("department", "")) | words(record.get("role", ""))
        secondary |= words((record.get("project_fit") or {}).get("hypothesis", ""))
        exact = terms & primary
        related = terms & secondary
        aliases = expanded & (primary | secondary)
        score = 4 * len(exact) + 2 * len(related - exact) + len(aliases)
        if not score:
            return None
        age, fresh = freshness(record.get("reviewed_at"), as_of)
        return {"id": record["id"], "record_path": path, "role": record.get("role"),
                "department": record.get("department"), "description": record.get("description"),
                "allowed_use": record["allowed_use"], "review_age_days": age,
                "freshness": fresh, "upstream_recheck_required": True,
                "matched_terms": sorted(exact | related), "matched_aliases": sorted(aliases),
                "retrieval_score": score, "discovery_only": candidate}
    curated = []
    for row in index["curated"]:
        rid = row["id"]
        if not ID.fullmatch(rid):
            warnings.append("Invalid resource ID: " + rid)
            continue
        path = "catalogs/resources/" + rid.replace("/", "__") + ".json"
        try:
            if row["path"] != path:
                raise ValueError("noncanonical path")
            record = load(root / path)
            if record.get("status") != "curated" or any(record.get(k) != row.get(k) for k in ("id", "department", "description", "allowed_use")):
                raise ValueError("index mismatch")
            if record["allowed_use"] not in ("reference-only", "integration-candidate", "project-tested"):
                raise ValueError("invalid curated permission")
            result = hit(record, path)
            if result:
                curated.append(result)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            warnings.append(rid + ": unreadable or inconsistent record (" + type(exc).__name__ + ")")
    leads = []
    if include_candidates:
        path = "discovery/candidates/seed-inventory.json"
        try:
            if index.get("candidate_queue") != path:
                raise ValueError("noncanonical queue")
            for record in load(root / path):
                if not ID.fullmatch(record.get("id", "")) or record.get("status") != "candidate" or record.get("allowed_use") != "discovery-only":
                    warnings.append("Invalid candidate record skipped")
                    continue
                result = hit(record, path, True)
                if result:
                    leads.append(result)
        except (OSError, ValueError, TypeError, KeyError):
            warnings.append("Candidate queue unavailable")
    order = lambda x: (-x["retrieval_score"], x["id"])
    return {"query": query, "as_of": as_of.isoformat(), "curated": sorted(curated, key=order)[:limit],
            "discovery_leads": sorted(leads, key=order)[:limit], "warnings": warnings,
            "no_curated_match": not curated, "scope": "Lexical retrieval only; no suitability or integration clearance."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--department")
    p.add_argument("--role")
    p.add_argument("--include-candidates", action="store_true")
    p.add_argument("--as-of", type=dt.date.fromisoformat)
    a = p.parse_args()
    try:
        result = search(a.query, limit=a.limit, department=a.department, role=a.role,
                        include_candidates=a.include_candidates, as_of=a.as_of)
    except (ValueError, OSError, KeyError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
