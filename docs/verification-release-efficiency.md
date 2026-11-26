# Verification & Release Efficiency Protocol — v2 (resource-first)

Applies to Foundry-guided CI optimization, test planning, regression investigation and release verification for existing and new client projects. This is agent guidance subordinate to the approved client architecture, owner scope and existing release gates. It does not automatically modify a client workflow, authorize deployment, or permit reducing required coverage.

## 0. Permanent owner priority: resource-first verification

Owner decision, 2026-11-26: conserve included runner minutes and avoid extra charges even if a release takes longer. Apply this default across Foundry-guided projects unless the owner explicitly authorizes a different project-specific priority.

Priority order:
1. Financial efficiency and hard spending boundaries: minimize total billed/weighted usage and protect included quota.
2. Verification integrity is a mandatory constraint: no reduced assertions, device cases, required gates, provenance or live checks to save resources.
3. Eliminate avoidable builds, runner setup, dependency installation, duplicate executions and unnecessary full-release triggers.
4. Reduce elapsed time only when it does not materially increase usage; exceptions require explicit owner approval.

Before initiating any metered work, establish the allowance, latest usage, billing period, other active runs, pending charges/reporting lag, likely incremental usage and safety reserve where evidence is available. Prefer a confirmed zero-spend stop budget; budget notifications alone do not prevent charges. Do not change billing, purchase capacity, or assume an unreadable balance is free. At an approaching limit or unknown capacity with credible risk, stage work without triggering CI and stop until capacity or authorization is established. The owner may choose slower releases. Never promise a savings figure from elapsed time alone.

Batch compatible changes into coherent release candidates. Use non-metered local/static checks first where available. Keep workflow candidates on non-triggering branches or as reviewable patches when a full run is not authorized; inspect all actual triggers before pushing. No dedicated benchmarking run merely to validate a cost optimization during quota pressure. Measure the next authorized normal release and distinguish measured runner seconds, billed/weighted minutes, queue time, storage and actual charges. Avoid double counting or treating alerts as a current live balance.

## 1. Establish the actual baseline

Before recommending changes, inspect the exact client revision, manifests, build scripts, workflow triggers, dependency graph, job/step definitions, test entrypoints, fixtures, artifacts, required checks, deploy conditions and production checks. Consult available recent comparable runs and logs. Record existing optimizations before suggesting them again. If timing data is absent, explicitly label the bottleneck hypothesis and collect measurements before promising savings.

Record the exact SHA/run/attempt, queue time, setup time, build time, test duration by suite and independent case, artifact time, deployment time, critical path (longest dependency chain), total billed runner minutes if available, runner capacity, timeout limits and flaky/failure history. Distinguish elapsed time from total compute cost. Compare several representative comparable runs when available (prefer at least five successful runs for a provisional baseline; use p95 only with a sufficiently large sample and state sample size). Account for browser, runner and dependency versions. Never infer that a job is sequential merely because logs arrive in order.

## 2. Change-impact analysis and early feedback

Map changed paths to behavior, shared state, interfaces, assets, build configuration, dependencies, test fixtures and deployment. Include transitive impact, shared UI hit targets, persistence, data migrations, security and device/browser behavior as relevant. List impacted suites and required full-release suites separately. Treat unknown impact as broad impact.

Run cheap syntax/static/unit checks first, preferably in an available local/non-metered environment. Use metered targeted runs only when their diagnostic value justifies their additional resource consumption and budget permits. Do not routinely run targeted suites in a separate paid or metered workflow before repeating them in a full release. For a normal release, fail early on cheap checks and avoid redundant execution. A targeted pass is evidence only for its scope; it is never production authorization. Keep every previously required release assertion and check; any proposed change to gate semantics requires separate explicit owner approval and equivalent or stronger evidence.

## 3. Parallelism and isolation

Inspect existing job graphs first. Prefer grouping compatible suites onto shared runners when doing so eliminates repeated setup, while keeping independent cases in fresh processes/contexts and preserving clear evidence. Split cases into separate jobs only for demonstrated isolation, platform limits, timeout needs or a measured resource benefit. Bounded parallelism is optional, never a speed-first default. Preserve all cases, assertions, native interactions, browser/device configurations, screenshots, negative paths and cross-case state assertions. Keep ordered/stateful sequences intact. Each shard must get clean fixtures, isolated browser/storage, server ports or runners and unique artifacts. Use an explicit expected-case manifest or equivalent gate aggregation: missing, skipped, cancelled or failed required cases block release. Do not use continue-on-error or fail-open conditions for required checks. When diagnosis warrants, allow independent siblings to finish (e.g. matrix fail-fast disabled) while retaining failure status. Confirm concurrency limits and budget; more jobs can reduce wall-clock time while increasing billed minutes and repeated setup. Serializing identical jobs by lowering max-parallel alone usually does not remove their compute or setup costs. Consolidate duplicated setup, measure aggregate usage and allow longer elapsed time within evidence-based job limits. Prefer minimal measured changes, no new dependency or paid capacity by default.

## 4. Build once when feasible, reuse safely

Find duplicate builds, dependency setup and browser installation first. For a suitable pipeline, build an immutable release artifact once from the candidate SHA and locked inputs, record a manifest and SHA-256, and give independent bundle tests and deployment the exact same bytes. Keep source-mode tests where already required. If platform/build differences or security prevent safe reuse, retain independent builds and prove deterministic identity where feasible. Verify artifact completeness, provenance, checksum and commit before use; prevent untrusted PR artifacts from entering privileged deploy jobs. Use scoped credentials only in deploy steps. Cache only appropriate dependency/download data using keys covering OS, architecture, runtime, lockfile/tool versions and relevant configuration; never cache credentials, test state or a prior release's pass status. Cache miss must be safe. Consult current platform documentation before adopting specific cache/action mechanisms.

## 5. Timeouts and failure handling

Instrument phase/case durations and record progress and bounded diagnostic artifacts. Distinguish step, browser operation and job budgets; reserve time for setup, cleanup and evidence upload. Set limits from observed successful durations plus explicit headroom, considering runner variance and platform maximums. With sparse data, use a provisional justified limit and revisit after comparable runs. An increase is appropriate for demonstrated slow progress with no failure evidence; it cannot repair a deterministic assertion or hang. Do not blindly extend timeouts or repeat until green.

Classify actual evidence:
- Product regression: assertion or user-visible failure; reproduce and make a minimal authorized repair.
- Test/fixture defect: prove mismatch with intended behavior; fix harness determinism or isolation while preserving meaningful assertions and coverage. Never force clicks to hide an interaction issue.
- Suspected flake: inconsistent equivalent-input outcomes; preserve logs, identify cause, isolate random/environmental factors; unknown remains unknown. A passing retry does not erase the first failure.
- Infrastructure/setup failure: runner, network, tooling, capacity or service evidence; bounded retry under existing authority if appropriate.
- Timeout/cancellation: identify last completed case and operation, elapsed limit and missing evidence. Unfinished cases are unverified. Distinguish platform cancellation from an assertion failure.
- Unknown: gather evidence or stop with a precise blocker.

Respect owner repair/retry limits and current branch head. Do not modify unrelated files or overwrite concurrent work. A platform-native retry of failed jobs may reuse successful jobs only when platform semantics, exact immutable SHA/inputs, artifact identity and the existing release policy support it; never borrow a pass from an older commit or silently omit a required suite. A new code/workflow commit requires fresh complete required verification under the client policy.

## 6. Release integrity and acceptance

Preserve the existing release dependency graph and gates in effect, including tests, security/approval checks, build, schema/migrations, deploy, rollback and live verification as applicable. Confirm every required job and case actually ran and succeeded for the exact release inputs; a green top-level run with skipped deploy or absent evidence is not proof of release. Verify the exact published revision/artifact digest, live health and relevant production smoke checks. Distinguish mocked services, emulated devices, and physical-device evidence. Report skipped, inaccessible or manual checks honestly. Never expose secrets or private client/player data in shared records.

Before adopting a CI optimization, agree on acceptance: unchanged functional coverage and safety gates, successful complete release verification, exact artifact identity where applicable, measured aggregate resource improvement (or equivalent usage with another justified benefit) versus comparable baseline, with no unapproved cost growth; elapsed-time improvement is optional, and reversible workflow changes. Report elapsed and runner-minute tradeoffs, incomplete measurements and rollback revision. If evidence is inconclusive, call the change experimental and retain the safer existing configuration or revert within authorized scope.

## 7. Required handoff

For a project release optimization, attach a compact record to the normal recommendation/solution record:
- Candidate revision, run IDs, source paths, existing optimizations and timing baseline or missing evidence.
- Impact map, targeted checks, full required gates and case inventory.
- Proposed changes, isolation/parallelism and artifact plan, timeout rationale, cost constraints, acceptance and rollback.
- Actual outcomes by job/case, exact release checksum and live evidence when applicable, failure classification and remaining limits.

Keep plans separate from verified outcomes. No new infrastructure, service, dependency, project mutation, scheduled task or release is authorized by this protocol.

## Decision examples (review scenarios, not executed client tests)

| Situation | Required decision |
|---|---|
| HUD changes affect shared map, door and chart controls | Run impacted checks early; keep full release regression gates. |
| Four suite jobs already run independently, one suite loops through four isolated viewports | Keep the existing case loop or consolidate setup by default; split only if isolation, timeout evidence or measured usage justifies it. Preserve every viewport and assertion; compare aggregate runner use before elapsed time. |
| Three cases pass and fourth is cancelled at a job timeout | Block release; capture last completed case, distinguish cancellation from assertion failure; justify provisional timeout or isolate cases. |
| A bundle is built by tests and again before deployment | Investigate immutable build reuse with exact SHA/digest and privilege separation; retain source-mode coverage. |
| A previous commit's test passed, but code/workflow changed | Require fresh complete release checks; no old pass substitution. |
| One required matrix shard is skipped or missing | Block release even if remaining jobs pass. |
| CI green but deploy was skipped or live digest differs | Report unverified/blocked release; do not claim deployment success. |
| Unavailable timings or constrained runner capacity | Disclose uncertainty; instrument/measure or retain current graph; no guaranteed speedup or unapproved spend. |

See the [observed timeout pattern](../implementation-patterns/verification-serial-case-timeout.md) for the motivating workflow shape.
