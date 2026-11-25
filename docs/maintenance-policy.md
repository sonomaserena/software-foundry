# Maintenance and continuous learning

Authority: approved blueprint sections 6–11, evaluation standard and operating protocol. This phase adds maintenance and knowledge capture to the existing private repository; no new infrastructure or autonomous discovery.

## Review triggers
- Before recommending any resource, verify current upstream evidence and exact artifact/version.
- Review age over 90 days, invalid or future review date, or missing record: refresh required. Earlier review dates are historical facts, not a guarantee of active maintenance.
- Reassess immediately on license/terms change, archive/rename, security advisory, dependency or permission change, failed compatibility check or new client constraints.
- Run the offline maintenance report on demand, and after inventory changes via the existing repository workflow. Reports identify work, never grant clearance. A manual upstream metadata collection may use the existing collector; compare fresh observations with stored evidence, then inspect changed documents. Metadata alone never updates the review date.
- No periodic ChatGPT task or scheduled GitHub job enabled. Revisit cadence when repeated maintenance is useful; GitHub Actions consumes account quota.

## Intake and revision
Search current records and queue first; deduplicate canonical owner/repo including renames. Stage new leads with evidence, capability, role, department, uncertainties and discovery-only permission. Do not run upstream commands or copy assets. Use the admission standard and retain explicit rejection/deferment reasons. Record reviewed changes with date, evidence links and hashes, prior/new value, rationale, reviewer, client impact and next review. Never silently replace licensing or security evidence. Keep the existing curated index, queue, per-resource records and department browsing guide reconciled. The current inventory validator enforces the foundational 100–150 range; before growing beyond that range or removing enough entries to fall below it, explicitly revise the validation target with owner approval. Do not admit weak resources to satisfy a count.

Where rights or safety change, cease affected use immediately; mark the finding in the review journal and remove the resource from recommendations pending review. The current canonical index contains curated records only; a lifecycle migration to needs-review/rejected/superseded must be reconciled with the index and audit before publication. Preserve historical evidence in Git; do not delete it to conceal a failed review. No automatic admission, permission promotion, dependency update or client changes.

## Learning loop
Before a new task, consult the [knowledge index](../verified-solutions/README.md) and [implementation patterns](../implementation-patterns/README.md) after reading the client source of truth. Match mechanism and constraints, not project names alone.
After an authorized task, record the problem, client revision, exact resource/version/license evidence (or explicitly no upstream resource), alternatives, adaptation, actual test command/evidence, outcome, limitations, rollback and date. Classify as verified-solution only when the stated acceptance criteria actually passed; scope verification to the environment tested. Failed, incomplete and untested approaches belong in the separate patterns library as observed failure or hypothesis. Never count a proposed fix as a success. Distinguish browser tests and physical devices. Redact secrets, personal data, private client content and sensitive logs; link to authorized evidence rather than copying it. No client implementation outcome is fabricated.

## Commands
`python3 scripts/check_freshness.py` for a current offline report; `--as-of YYYY-MM-DD` for replay; `--output evaluations/freshness-report.json` to save. Optional `--snapshot PATH` compares metadata hashes and observed repository state; only snapshots collected after the relevant review date are considered (same-day date-only reviews are ambiguous and excluded). Changes are alerts requiring independent verification. Missing or inaccessible metadata is unknown. The report never changes catalog records.

Use the [review template](../templates/resource-review.md) and [outcome template](../templates/solution-record.md) for durable records. Review through ordinary Git history; check the diff, validate affected records, update relevant indexes, and disclose open blockers.
