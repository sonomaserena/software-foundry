# Observed failure: connector bulk-read limit

Date: 2026-11-25. Classification: observed-failure, not verified client solution.
Project: Software Foundry Phase 02, [inventory index baseline](https://github.com/sonomaserena/software-foundry/commit/84f80a0b01910f792de2ff5041496fdeda4a86f5).
Problem: a single connector orchestration attempted to read the index, schema and 25 individual resource files. Execution returned "Code Mode exceeded the maximum number of tool calls." No complete audit was returned from that attempt. Exact service limits were not determined and may vary.
Mitigation: smaller batches successfully retrieved 12 and 14 individual records plus index reads; then a repository-side offline validator performed the full audit. See [verified validator solution](../verified-solutions/foundry-inventory-integrity.md) and [audit report](../evaluations/inventory-integrity.json).
Tests/observations: failed large retrieval; successful smaller reads; full published validation report with 100 records read and zero errors. No additional upstream resource or dependency adopted. No client or physical-device test applicable.
Lesson: avoid assuming arbitrary tool-call fan-out. For repetitive whole-repository checks, prefer bounded reads or a repeatable local/CI validator. Do not claim completion after a truncated or failed call. Check current tool access and limits before applying this pattern.
Rollback: no changes resulted from the failed call; validator can be reverted independently. No secret or private payload included.
