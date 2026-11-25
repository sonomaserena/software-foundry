# Phase 04 — Agentic Operations closeout

Date: 2026-11-25
Status: COMPLETE — repository-first agent instructions, retrieval and deterministic scenario checks.

## Deliverables
- [Agent entrypoint](../AGENTS.md)
- [Five-mode operating protocol](../docs/operating-protocol.md)
- [Read-only catalog search](../scripts/search_catalog.py), with synonym groups, role and department filters, review-age flags, and separated opt-in discovery leads
- [Scenario tests](../tests/test_agent_scenarios.py) and [published validation report](operations-validation.json)

## Acceptance evidence
Nine offline scenarios passed, with zero failures, errors or skipped tests: spherical globe navigation retrieval, commercial ephemeris gate, terrain inspiration, budget app distribution, stale/missing evidence, untrusted catalog text, candidate separation, no-match handling, and deterministic role filtering. Catalog remains 100 reference-only curated resources. No external code execution or client changes occurred.

## Limitations and decisions
Search uses deterministic lexical weighting and hand-authored synonym groups rather than embeddings or a paid search service. Results rank retrieval relevance only and cannot establish licensing, safety, compatibility or actual suitability. Review freshness is based on stored date; upstream verification is always required before use. Connector-only agents may browse index and individual records without a local Python runtime. Offline scenario tests verify retrieval and policy logic, not actual LLM compliance in independent sessions; that requires practical client-task evaluation in Phase 05. No automatic admissions, plugin, scheduled discovery or client access changes were introduced.

## Next milestone
Phase 05 — Project Integration. Inspect actual Astral Bloom and Mallow Skies repository state, create verified project profiles, establish approved client pointers, and test representative real client tasks with scope and evidence safeguards. Client pointers do not grant repository access.
