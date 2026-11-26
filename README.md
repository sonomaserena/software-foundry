# Software Foundry

Agentic software resource discovery, evaluation, procurement, and implementation intelligence.

## Start here

- [Approved blueprint](docs/Software-Foundry-Architectural-Blueprint.md)
- [Reviewed catalog](catalogs/index.json)
- [Candidate queue](discovery/candidates/seed-inventory.json)
- [Resource schema](schemas/resource.schema.json)
- [Admission standard](docs/evaluation-standard.md)

## Phase 02 — complete

The minimum target is met: 100 reference-only reviewed resources across all 15 departments, with 26 pending candidates. The [integrity audit](evaluations/inventory-integrity.json) passed all structural checks. See the [Phase 02 closeout](evaluations/phase-02-closeout.md) and [department browsing guide](catalogs/departments/README.md). Candidate classifications and upstream identities remain provisional until verified. Phase 03 (Intelligence) is complete.

Consult a resource record for evidence. Reference-only access permits consulting documentation for research; it is not permission to install, execute, copy code/assets, or deploy. Before reuse, check client architecture, commercial rights, dependencies, security, cost and tests. No client-project modifications are part of this milestone.

## Phase 03 — complete

- [Role-aware evaluation standard](docs/evaluation-standard.md)
- [Licensing and security rules](docs/licensing-and-security.md)
- [Project assessment template](templates/project-assessment.json)
- [Recommendation template](templates/recommendation.md)
- [Illustrative assessments](evaluations/project-assessments/)
- [Published validation results](evaluations/intelligence-validation.json)
- [Phase 03 closeout](evaluations/phase-03-closeout.md)

The offline evaluation checks passed three illustrative cases (seven candidate decisions). Existing resources remain reference-only; no integration or project testing is implied. Phase 04 — Agentic Operations is complete.

## Phase 04 — complete

- [Agent entrypoint](AGENTS.md)
- [Five-mode operating protocol](docs/operating-protocol.md)
- [Read-only catalog search](scripts/search_catalog.py)
- [Scenario tests](tests/test_agent_scenarios.py) and [validation report](evaluations/operations-validation.json)
- [Phase 04 closeout](evaluations/phase-04-closeout.md)

Run `python3 scripts/search_catalog.py "spherical navigation mobile touch" --limit 8` from a local checkout, or browse the index through a repository connector. Search results never authorize integration. Nine deterministic offline scenarios passed. Phase 05 — Project Integration is closed for the active client, Astral Bloom. Mallow Skies is deferred following owner confirmation that its repository was deleted.

## Phase 05 — active-client closeout

- [Astral Bloom verified profile](project-profiles/astral-bloom.md)
- [Real client HUD consultation](evaluations/project-assessments/astral-bloom-hud-reference.md)
- [Mallow Skies deferred client placeholder](project-profiles/mallow-skies.md)
- [Integration progress and evidence](evaluations/phase-05-progress.md)

Astral Bloom can consult Foundry via its new AGENTS.md, provided the agent can access both repositories. Only agent guidance changed. The owner confirmed the original Mallow Skies repository was deleted and may be recreated. The original two-client acceptance gate is partially fulfilled; the second client is deferred until revival. Phase 06 (Continuous Growth) is complete.

## Phase 06 — complete

- [Maintenance policy](docs/maintenance-policy.md)
- [Freshness checker](scripts/check_freshness.py) and [freshness report](evaluations/freshness-report.json)
- [Maintenance validation](evaluations/maintenance-validation.json)
- [Resource review template](templates/resource-review.md) and [outcome template](templates/solution-record.md)
- [Verified Solutions Library](verified-solutions/README.md) and [failure patterns](implementation-patterns/README.md)
- [Phase 06 closeout](evaluations/phase-06-closeout.md)

Run `python3 scripts/check_freshness.py` on demand. Seven maintenance tests passed; no scheduled discovery or automatic promotion is enabled. The foundational roadmap is operational for Astral Bloom; Mallow Skies remains deferred. Recheck upstream before use and capture actual outcomes after authorized work.

## Verification & release efficiency

- [Verification & Release Efficiency Protocol](docs/verification-release-efficiency.md) — resource-first verification, quota-aware release staging, shared runner setup, artifact reuse, evidence-based timeouts, failure classification and release integrity.
- [Observed serial-case timeout pattern](implementation-patterns/verification-serial-case-timeout.md) — evidence and candidate mitigation; client performance improvement not yet verified.

The protocol extends agent operations without altering the approved foundational roadmap, catalog permissions or any client workflow. Apply it within owner-authorized project scope; preserve complete release gates.

## Bulk evidence collection

- [Collector](scripts/collect_upstream_evidence.py)
- [Offline tests](tests/test_collect_upstream_evidence.py)
- [GitHub Actions workflow](https://github.com/sonomaserena/software-foundry/actions/workflows/collect-upstream-evidence.yml)

The collector requests GitHub metadata for pending candidates. Its output, when a run succeeds, is `discovery/evidence/upstream-metadata.json`. Metadata is discovery-only; it is not a human or agent evaluation, a security audit, or a license clearance. Missing fields are reported as errors. The workflow does not admit or install any upstream resource.

The repository-first system requires no additional dedicated paid infrastructure. GitHub Actions usage is subject to the account's included minutes and billing settings. The foundational implementation is operational; future client integrations and evidence-driven maintenance follow the existing protocol.

## Autonomous development (opt-in)

- [Autonomous Development Protocol](docs/autonomous-development-protocol.md)
- [Client ledger template](templates/autonomous-development-ledger.json)
- [Release supervisor invocation](templates/autonomous-release-supervisor.md)

Three bounded autonomy levels use the existing client repository and release pipeline. An explicit owner grant is required for activation; scheduled write access and unattended multi-milestone execution remain to be demonstrated through actual authorized work.
