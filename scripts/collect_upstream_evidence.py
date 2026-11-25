#!/usr/bin/env python3
"""Collect public upstream metadata. Never admits records or executes upstream code."""
import argparse
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

class SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        if parsed.scheme != "https" or parsed.netloc != "api.github.com":
            raise ValueError("Blocked redirect outside GitHub API")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def get_json(path, token, opener=None):
    opener = opener or urllib.request.build_opener(SameHostRedirect())
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "Software-Foundry-evidence"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(API + path, headers=headers)
    for attempt in range(3):
        try:
            with opener.open(req, timeout=25) as response:
                return json.load(response), None
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(2 ** attempt)
                continue
            return None, "HTTP " + str(exc.code)
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            if attempt < 2:
                time.sleep(2 ** attempt)
                continue
            return None, "network or response error"
    return None, "request failed"

def collect(candidate, fetch):
    slug = candidate["upstream"]
    if not SLUG.fullmatch(slug):
        raise ValueError("Invalid repository identifier")
    path = "/repos/" + "/".join(urllib.parse.quote(p, safe="") for p in slug.split("/"))
    record = {"id": candidate["id"], "upstream": slug, "state": "evidence-only",
              "allowed_use": "discovery-only", "errors": {}, "repository": None,
              "readme": None, "root_license": None, "latest_commit": None}
    repo, err = fetch(path)
    if err or not isinstance(repo, dict):
        record["errors"]["repository"] = err or "unexpected response"
        return record
    canonical = repo.get("full_name")
    if not isinstance(canonical, str) or not SLUG.fullmatch(canonical) or repo.get("private") is not False:
        record["errors"]["repository"] = "canonical public repository not confirmed"
        return record
    record["repository"] = {k: repo.get(k) for k in ("full_name", "html_url", "description",
                             "default_branch", "archived", "pushed_at", "language", "topics")}
    base = "/repos/" + "/".join(urllib.parse.quote(p, safe="") for p in canonical.split("/"))
    for key, suffix in (("readme", "/readme"), ("root_license", "/license"),
                        ("latest_commit", "/commits?per_page=1")):
        value, err = fetch(base + suffix)
        if err:
            record["errors"][key] = err
            continue
        if key == "latest_commit":
            if not isinstance(value, list) or not value:
                record["errors"][key] = "no commit returned"
                continue
            head = value[0]
            record[key] = {"sha": head.get("sha"), "url": head.get("html_url"),
                           "date": (head.get("commit") or {}).get("committer", {}).get("date")}
        elif isinstance(value, dict):
            record[key] = {"sha": value.get("sha"), "url": value.get("html_url"),
                           "path": value.get("path")}
            if key == "root_license":
                record[key]["spdx"] = (value.get("license") or {}).get("spdx_id")
        else:
            record["errors"][key] = "unexpected response"
    return record

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, default=ROOT / "discovery/candidates/seed-inventory.json")
    parser.add_argument("--output", type=Path, default=ROOT / "discovery/evidence/upstream-metadata.json")
    parser.add_argument("--limit", type=int, default=0, help="zero means entire queue")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be non-negative")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        parser.error("GH_TOKEN is required for bulk requests; never commit credentials")
    candidates = json.loads(args.queue.read_text(encoding="utf-8"))
    if not isinstance(candidates, list):
        raise ValueError("Queue must contain an array")
    selected = candidates[:args.limit] if args.limit else candidates
    if len({x["id"] for x in selected}) != len(selected):
        raise ValueError("Duplicate candidate ID")
    if any(x.get("status") != "candidate" or x.get("allowed_use") != "discovery-only" for x in selected):
        raise ValueError("Evidence collector expects discovery-only candidates")
    items = []
    for candidate in selected:
        item = collect(candidate, lambda path: get_json(path, token))
        items.append(item)
        print(candidate["id"] + ": " + ("gaps" if item["errors"] else "metadata collected"), flush=True)
        time.sleep(0.15)
    report = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
              "purpose": "Metadata leads only; inspect upstream documents, license and source before admission.",
              "count": len(items), "complete_metadata": sum(not x["errors"] for x in items),
              "records": items}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Evidence records:", len(items), "complete metadata:", report["complete_metadata"])

if __name__ == "__main__":
    main()
