# Decision log

Date for all entries: December 12, 2026 (Africa/Cairo).

| ID | Decision | Status and rationale |
| --- | --- | --- |
| D01 | Execute M0 only; explicit approval before M1 | Mandatory user boundary; followed |
| D02 | Static single-hand scope and three distinct prediction states | Mandatory user requirement |
| D03 | Prefer HaGRIDv2-1M official landmark annotations | Proposed; bounded probe supports feasibility; exact license and coordinate contract remain gates |
| D04 | Candidate nine-class mapping in dataset-discovery.md | Proposed; names verified, semantic/quality approval deferred to M2 |
| D05 | Start with 21x2 normalized-image coordinates; discard inference z | Proposed; sampled source landmarks are 2D. Subject to parity validation |
| D06 | Preserve direction; wrist subtraction and single-scalar normalization | Proposed; avoid rotation invariance that could conflate thumbs up/down |
| D07 | Use installed Python 3.12 instead of preferred 3.11 | Proposed for approval; current scikit-learn and NumPy metadata require >=3.12; no interpreter installed or changed |
| D08 | Dummy + Logistic Regression + Random Forest first | Proposed; meets baseline and two-comparison requirement with CPU-friendly methods |
| D09 | Preserve official splits; grouped training CV; validation-only thresholds | Required leakage policy, proposed concrete implementation |
| D10 | Keep validation separate for calibration; final model trained on official train only | Proposed; avoids invalidating tuned confidence thresholds by refitting on validation |
| D11 | Browser WebRTC on localhost is delivery baseline; cloud optional | Proposed; research supports feasibility, actual camera untested |
| D12 | Do not redistribute dataset rows or detector asset until terms reviewed | Interim engineering policy because exact permissions remain unresolved |
| D13 | Overall M0 WARN | Verified discovery complete; unresolved legal/geometry/dependency/runtime evidence |

Approval requested for the next step: begin M1 with Python 3.12 as the preferred interpreter and a CPU-first stack. Dataset route and nine-class taxonomy remain conditional recommendations; M2 must validate them before they become final. No approval has been assumed and no M1 work performed.
