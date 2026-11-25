# Verified solution: offline inventory integrity validation

Date: 2026-11-25. Status: verified-solution, restricted to Foundry structural validation.
Project: Software Foundry. Implementation commits [validator](https://github.com/sonomaserena/software-foundry/commit/4e57501c5e103d9e4d289e85b85cc5f3b414fd3f) and [workflow](https://github.com/sonomaserena/software-foundry/commit/8bf59c5986dfbc66928bea05b83832dc1d808269).
Problem: confirm all indexed resource files exist, match catalog records and carry required evidence; connector bulk-read cap prevented an efficient one-shot inspection.
Authority: approved Phase 02 inventory acceptance check.
Resource: existing Python standard library and GitHub Actions; no catalog resource imported. No external code copied; workflow uses pinned checkout action; independent dependency/license review is outside this record.
Alternatives: multiple connector batches, or an offline repository-side validator; selected the latter to inspect the full checkout and make validation repeatable.
Adaptation: `scripts/validate_inventory.py` checks v1 schema fields and conditionals, canonical paths, evidence kinds, inventory uniqueness, department coverage and index reconciliation.
Actual validation: GitHub Actions ran `python3 scripts/validate_inventory.py --output evaluations/inventory-integrity.json`; [published report](../evaluations/inventory-integrity.json) was retrieved and confirmed 100 records read, 126 unique IDs including 26 candidates, zero structural errors, 15 departments. No physical-device test applicable.
Limitations: structural validation does not verify underlying upstream claims, licenses, vulnerabilities or project suitability. Current validator enforces foundational target range. Future schema or lifecycle changes require validator updates.
Rollback: revert validator/workflow commits if necessary; no client changes or external data migration. Preserve audit history.
Transfer conditions: suitable for small repository-first catalogs with canonical per-record JSON; adapt schema and acceptance constraints before reuse. Re-run against current checkout.
