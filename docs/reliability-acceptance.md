# Reliability acceptance checklist

Baseline source review and historical CI identify application lifecycle and error-state improvements. This document is a test plan, not implementation or fresh test evidence.

| Scenario | Expected behavior |
| --- | --- |
| Stop after recognition | Active label and confidence cleared; stopped status visible |
| Restart | Fresh processor and detector; counters begin for new session |
| Navigate away | Resources closed; no new processing |
| Model retry | Session factory uses current artifact, not a stale reference |
| Invalid image/frame | Explicit invalid-input state; previous prediction not shown as current |
| Detector failure | Safe processing status distinct from invalid hand geometry |
| Classifier failure | Safe processing status; no incorrect label |
| Overlay failure | No stale prediction; safe fallback |
| Local detector mismatch | Reject unexpected asset; no automatic local retrieval |
| Valid recognized/unknown/no-hand/multiple-hands | Original classification semantics preserved |

Use synthetic fixtures and mocks for new tests. Existing frozen academic artifacts, metrics, data, final-test ledger and notebooks are out of scope. No production changes. Reconcile shared files with the authorized deployment version before implementing. Report actual lint, format and test results, including skips and blockers.
