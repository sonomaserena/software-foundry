# Software Foundry

Agentic software resource discovery, evaluation, procurement, and implementation intelligence.

## Start here

- [Approved blueprint](docs/Software-Foundry-Architectural-Blueprint.md)
- [Reviewed catalog](catalogs/index.json)
- [Candidate queue](discovery/candidates/seed-inventory.json)
- [Resource schema](schemas/resource.schema.json)
- [Admission standard](docs/evaluation-standard.md)

## Phase 02 — in progress

The reviewed catalog and candidate queue are the canonical inventory counts. The target is 100–150 reviewed resources. Candidate classifications and upstream identities remain provisional until verified.

Consult a resource record for evidence. Reference-only access permits consulting documentation for research; it is not permission to install, execute, copy code/assets, or deploy. Before reuse, check client architecture, commercial rights, dependencies, security, cost and tests. No client-project modifications are part of this milestone.

## Bulk evidence collection

- [Collector](scripts/collect_upstream_evidence.py)
- [Offline tests](tests/test_collect_upstream_evidence.py)
- [GitHub Actions workflow](https://github.com/sonomaserena/software-foundry/actions/workflows/collect-upstream-evidence.yml)

The collector requests GitHub metadata for pending candidates. Its output, when a run succeeds, is `discovery/evidence/upstream-metadata.json`. Metadata is discovery-only; it is not a human or agent evaluation, a security audit, or a license clearance. Missing fields are reported as errors. The workflow does not admit or install any upstream resource.

The repository-first system requires no additional dedicated paid infrastructure. GitHub Actions usage is subject to the account's included minutes and billing settings. Agent operating protocols and client integration remain later milestones.
