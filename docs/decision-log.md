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

The preceding entries record M0 decisions. M1 approval was subsequently granted explicitly by the user; the M0 baseline is preserved in Git.

## M1 decisions

| ID | Decision | Status and rationale |
| --- | --- | --- |
| D14 | Python 3.12.10, uv and local .venv; CPU-first | Approved by user; exact dependency set is resolved in uv.lock |
| D15 | Private GitHub development, main baseline, M1 feature branch and PR | Approved; no merge or public visibility change authorized |
| D16 | OpenCV contrib as the sole provider | Chosen because MediaPipe requires it; do not additionally install opencv-python |
| D17 | HaGRID agreement is custom, not CC | Verified from actual English PDF; academic local work viable, public artifact classification remains a review gate |
| D18 | Separately retrieved Apache-2.0 official MediaPipe smoke resources | Official model-card and test-package evidence; payloads remain untracked and hash-pinned |
| D19 | Synthetic infrastructure training only; no gesture model | M1 boundary; explicit unavailable-model behavior prevents fabricated predictions |
| D20 | Windows and Linux hosted CI matrix | Tests the universal lockfile on both target development and likely deployment platforms; no webcam or large data |
| D21 | No optional Plotly/XGBoost | Defer to reduce dependencies and preserve deadline |

M2 requires a new explicit approval. Dataset parity and the public artifact review must not be mistaken for resolved issues.

D22: Actual native-library loads were blocked by Windows Application Control; keep local M1 runtime status BLOCKED, retain failures in test evidence, and do not modify security policy. Preserve work in a draft PR for review and observe hosted CI separately. This does not grant local acceptance, merge approval or M2 authorization.

D23: Initial hosted CI found separate portability/test defects. Add Linux EGL/GLES dependencies, use the actual HandLandmark module export, and replace AppTest's incompatible mock with an actual HTTP/WebSocket app session. Preserve the failed run reference; do not describe hosted failures as local security-policy problems.
