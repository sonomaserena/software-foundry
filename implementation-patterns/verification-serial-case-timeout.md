# Verification timeout in a sequential case group

**Classification:** Observed workflow cancellation; proposed mitigation, not a verified solution. **Date:** 2026-11-25.

An owner-authorized mobile UI release had four independent top-level verification jobs, one of which ran four responsive cases sequentially in a single headless Chromium process. The other three jobs passed; the responsive job was cancelled at its configured 35-minute limit and deployment was skipped. The responsive test used a new isolated browser context for each case and performed its own bundle build; deployment also had a separate build step. The underlying client code and run were inspected at the original failure revision. No private logs, user data or credentials are reproduced here.

The available job summaries establish cancellation and successful sibling jobs, but did not expose phase timestamps. The automation's earlier report recorded the first three viewports passing and the desktop case unfinished; no desktop assertion failure was reported. Per-case duration, runner cost, full successful baseline and cause of slow execution remain unmeasured here.

**Candidate mitigation:** Measure per-case times, consider bounded independent viewport jobs with all assertions preserved and unique artifacts, and evaluate immutable bundle reuse. A justified provisional timeout increase can unblock a slow release; it is not proof of a performance fix. Already-independent top-level jobs need no redundant parallelization. Never treat cancelled cases as passed or publish on partial success.

**Acceptance:** Verify every original case and full release gate; compare elapsed critical path and billed runner minutes under comparable conditions; ensure exact build provenance and live verification; retain rollback. No client workflow changes or speedup verification were performed as part of recording this pattern.

See [Verification & Release Efficiency Protocol](../docs/verification-release-efficiency.md).
