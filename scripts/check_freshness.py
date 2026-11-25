#!/usr/bin/env python3
"""Offline review-age and optional metadata drift report. Never alters inventory."""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ID = re.compile(r"^[a-z0-9_.-]+/[a-z0-9_.-]+$")

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def review_date(value):
    try:
        return dt.date.fromisoformat(value)
    except (TypeError, ValueError):
        return None

def compare(record, observation):
    if not observation or observation.get("errors"):
        return ["metadata-incomplete"]
    repo = observation.get("repository") or {}
    flags = []
    if not isinstance(repo.get("full_name"), str) or repo["full_name"].lower() != record["id"]:
        flags.append("identity-changed-or-unknown")
    for key, observed in (("archived", repo.get("archived")), ("branch", repo.get("default_branch")),
                          ("last_observed_commit", (observation.get("latest_commit") or {}).get("sha"))):
        prior = (record.get("maintenance") or {}).get(key)
        if prior is None or observed is None:
            flags.append(key + "-unknown")
        elif prior != observed:
            flags.append(key + "-changed")
    for key, kind in (("readme", "readme"), ("root_license", "license")):
        old = next((e.get("sha") for e in record.get("evidence", []) if e.get("kind") == kind), None)
        new = (observation.get(key) or {}).get("sha")
        if not old or not new:
            flags.append(kind + "-hash-unknown")
        elif old != new:
            flags.append(kind + "-hash-changed")
    return flags

def report(root=ROOT, as_of=None, snapshot=None):
    as_of = as_of or dt.datetime.now(dt.timezone.utc).date()
    index = load(root / "catalogs/index.json")
    entries, errors = [], []
    snap_date = None
    observed = {}
    if snapshot is not None:
        try:
            stamp = dt.datetime.fromisoformat(snapshot["generated_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                raise ValueError("snapshot timestamp missing zone")
            snap_date = stamp.astimezone(dt.timezone.utc).date()
            if snap_date > as_of:
                raise ValueError("snapshot is in the future")
            for item in snapshot["records"]:
                if item["id"] in observed:
                    raise ValueError("duplicate snapshot id")
                observed[item["id"]] = item
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            errors.append("Invalid snapshot: " + str(exc))
            snap_date, observed = None, {}
    seen = set()
    for row in index["curated"]:
        rid = row["id"]
        flags = []
        age = None
        metadata = "not-requested" if snapshot is None else "not-comparable"
        try:
            if rid in seen or not ID.fullmatch(rid):
                raise ValueError("duplicate or invalid id")
            seen.add(rid)
            path = "catalogs/resources/" + rid.replace("/", "__") + ".json"
            if row["path"] != path:
                raise ValueError("noncanonical path")
            record = load(root / path)
            if record.get("status") != "curated" or any(row.get(k) != record.get(k) for k in ("id", "department", "description", "allowed_use")):
                raise ValueError("index mismatch")
            reviewed = review_date(record.get("reviewed_at"))
            if reviewed is None:
                flags.append("review-date-unknown")
            else:
                age = (as_of - reviewed).days
                if age < 0:
                    flags.append("review-date-future")
                elif age > 90:
                    flags.append("review-over-90-days")
            if snapshot is not None:
                if snap_date and reviewed and reviewed < snap_date:
                    drift = compare(record, observed.get(rid))
                    flags.extend(drift)
                    metadata = "alert" if drift else "no-observed-change"
                else:
                    flags.append("snapshot-not-newer-than-review-or-unknown")
        except (OSError, TypeError, ValueError, KeyError) as exc:
            errors.append(rid + ": " + type(exc).__name__)
            flags.append("record-unavailable-or-inconsistent")
        entries.append({"id": rid, "review_age_days": age, "flags": flags,
                        "refresh_required": bool(flags), "metadata": metadata,
                        "upstream_recheck_required": True})
    return {"status": "failed" if errors else "passed", "as_of": as_of.isoformat(),
            "records_checked": len(entries), "refresh_required": sum(e["refresh_required"] for e in entries),
            "metadata_comparison_requested": snapshot is not None,
            "errors": errors, "entries": entries,
            "scope": "Offline review age and optional metadata differences; no live rights, safety, maintenance or compatibility clearance."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of", type=dt.date.fromisoformat)
    p.add_argument("--snapshot", type=pathlib.Path)
    p.add_argument("--output", type=pathlib.Path)
    a = p.parse_args()
    result = report(as_of=a.as_of, snapshot=load(a.snapshot) if a.snapshot else None)
    payload = json.dumps(result, indent=2) + "\n"
    print(payload)
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(payload, encoding="utf-8")
    return int(result["status"] != "passed")

if __name__ == "__main__":
    sys.exit(main())
