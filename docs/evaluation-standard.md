# Resource evaluation standard — v2 (Phase 03)

Governing authority: [approved blueprint](Software-Foundry-Architectural-Blueprint.md), sections 6–8. This standard refines the Phase 02 admission rules; it does not promote any existing resource or alter the approved architecture.

## Evidence and scope

Define the question, intended use (discovery, reference, integration), role, exact candidate/version, comparison set, project constraints and assessment date. For a live project decision, first inspect its authoritative blueprint, current implementation, dependency manifests and relevant tests; record revision and paths. If unavailable, label the assessment illustrative or incomplete and block integration. Distinguish upstream claims, direct observations, independent tests and unknowns. Record links and revision/blob hashes where available. Review current upstream evidence before use; review age greater than 90 days requires refresh. A recent review is not proof of recent releases. Recheck high-risk components more frequently.

## Gates (pass, fail, unknown, not-applicable)

| Gate | Required evidence |
|---|---|
| Identity | Canonical upstream, intended artifact/version, provenance and available documentation |
| Rights | Terms appropriate to requested use; root, package, data, assets, dependencies and service terms as applicable |
| Security | Intended execution/data flows, privilege, dependency and supply-chain review appropriate to the use |
| Relevance | Demonstrated capability or relevant reference; known constraints documented |
| Project fit | Actual project revision, runtime, device, budget, constraints and compatibility assessment for integration |
| Freshness | Current upstream check and review age; stale records need refresh |
| Authority | Requested operation is permitted by catalog allowed-use and owner scope; no automatic execution, copying or deployment |

For discovery, only research is permitted. For reference, identity and relevance must be established before recommendation; rights/security may remain unknown only if use is limited to reading lawful public documentation/source, with no copying, installation, executing, sensitive data transfer or deployment. If even reference access is unlawful or unsafe, block it. For integration all seven gates are required and must pass; any fail blocks, and unknown or not-applicable defers until the requirement is resolved. For reference or discovery, justify any not-applicable gate explicitly. A catalog reference-only record must never become an integration candidate merely through a score. See [licensing and security](licensing-and-security.md). Owner authorization and project validation remain separate from scoring.

## Dimensions and anchors

Rate each applicable dimension 0–5, higher always better. Use null (unknown) if evidence is missing, and N/A for genuinely irrelevant dimensions with rationale; do not treat either as zero. Every numeric score must cite evidence and explain why it meets the anchor.

| Score | Meaning |
|---:|---|
| 0 | Verified unusable or contradicts the requirement |
| 1 | Severe evidenced limitations |
| 2 | Partial suitability with substantial caveats |
| 3 | Adequate for the defined use with manageable caveats |
| 4 | Strong, directly relevant evidence; limited remaining friction |
| 5 | Demonstrated excellent fit under the defined conditions, supported by independent verification where meaningful |

| Dimension | What to examine |
|---|---|
| Capability | Required behavior, missing functions, accuracy and scope |
| Documentation | Usage examples, clarity, migration/support instructions |
| Maintenance | Archive status, releases/commits, issue context, role-appropriate stability |
| Integration burden | Runtime, dependency surface, migration, team effort and rollback; higher = lower burden |
| Device/performance | Relevant benchmark, memory, battery, accessibility, browser/device tests |
| Cost | Upfront and recurring charges, compute, hosting, tooling and opportunity cost; higher = more affordable |
| Operational risk | Privacy, privileges, supply chain, support and recoverability; higher = lower observed risk |

Use role-specific relevance: directory (coverage, taxonomy, link quality, license independence); reference/example (mechanism relevance, explanation, reproducibility, historical value); dependency (API, version, maintenance, rights and integration tests); tool (execution environment, permissions, outputs, costs); asset (specific file provenance, rights, format, accessibility and performance). Device/performance can be N/A for a directory research-only assessment, but never N/A simply because a production library has not been measured.

## Comparison and decisions

Use the same task, intended use, conditions and dimensions for comparable candidates. No universal library scores. The default comparison uses equal importance across applicable dimensions, with no aggregate score when any applicable rating is unknown. The offline v1 evaluator implements equal-weight comparison only; any predeclared custom priorities are a documented qualitative judgment. If evidence is complete, display the arithmetic mean and its denominator; optional project-specific priorities must be stated before scoring and do not override gates. Never compare aggregate scores across different applicable dimension sets. Prefer a transparent dimension-by-dimension comparison when incomplete. Stars/forks are discovery signals, not score evidence.

Decision order: blocked (applicable gate fails); deferred (required gate unknown or stale); reference-only (reference gates pass; no reuse); eligible-for-consideration (integration gates pass; no automatic authorization). Discovery-only records stay leads. A score cannot override a gate. Recommend a minimal next step, alternatives including existing code/no dependency, reasons for rejection/deferment, tradeoffs, verification criteria and rollback. Record confidence and unknowns; do not claim project-tested until tests are actually run and recorded. The assessment is version-specific and expires or needs recheck when upstream/project constraints change.

## Admission continuity

The existing 100 curated records are reference-only and remain unchanged. Candidate entries remain discovery-only; inspect actual upstream documentation and license, provenance and relevant maintenance/security concerns before admitting. Record explicit unknowns. A directory's terms do not license linked resources. Phase 03 assessments are separate records under evaluations/project-assessments and use the [assessment template](../templates/project-assessment.json). See [recommendation template](../templates/recommendation.md).
