# Risks and mitigations

| Risk / status | Impact | Practical mitigation and fallback | Closure gate |
| --- | --- | --- | --- |
| Exact HaGRID license unread / unresolved | Data and artifact release permissions unclear | Read official English PDF; record modifications and attribution; keep data private. If unsuitable, request approved alternative or consented collection | M2 before acquisition/release |
| Annotation coordinate/generator mismatch / unresolved | Training features differ from live features | Validate ordering, axes, aspect ratios, mirroring and association; compare same-image runtime detections where lawful. Re-extract bounded licensed images if incompatible | M2 |
| Archive memory pressure / observed 8 GiB RAM | Full JSON loading may exhaust memory | Stream selected members/classes, persist compact numeric rows, limit workers; reduce sample budget transparently | M2–M4 |
| Download endpoint changes | Delayed data access | Retries, ranges, hashes and source revision; author-approved mirror only; no silent dataset switch | M2 |
| Hand/label alignment or missing landmarks | Incorrect labels and selection bias | Validate list alignment and finite 21x2 schema, log per-class rejection and inspect samples | M2–M3 |
| Subject or duplicate leakage | Optimistic evaluation | Preserve splits, group CV, assert identity/hash separation; quarantine contaminated records before training | M2–M5 |
| Confidence on unknowns | False acceptance | Validation-selected rejection with held-out negatives; disclose calibration/unknown limits | M5–M7 |
| Webcam permission, NAT, firewall or callback lifecycle | Live app acceptance fails | Localhost browser WebRTC first; explicit permission errors, STUN/TURN for remote, session isolation, stop/restart tests; camera snapshots are not an accepted substitute | M7 |
| Package / native wheel conflicts | Environment unusable | Prefer observed Python 3.12; resolve and smoke-test before pinning; exactly one OpenCV provider; if latest fails, evaluate compatible earlier release set | M1 |
| Model asset license or availability | Detector cannot ship | Official separate retrieval with hash and reviewed asset terms; do not assume source license covers weights; alternative licensed detector needs explicit contract review | M1–M2 |
| Tight deadline | Mandatory work unfinished | Deliver baseline and two comparisons first; bound tuning, defer all bonuses; disclose revised readiness if needed | Every milestone |
| Single-subject fallback | Weak generalization evidence | Multiple consenting subjects with grouped splits; otherwise explicitly report within-subject limitation and seek scope approval | Dataset fallback approval |
| Privacy / secrets | Public disclosure | Keep webcam media and credentials out of Git; no recording by default; review before public delivery | M10 |

All issues belong to the individual developer. GTX 1650 availability does not imply MediaPipe Python GPU support on this platform; CPU is the baseline. No blocker currently prevents documentation or environment planning, so status is WARN rather than BLOCKED.
