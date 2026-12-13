# Risks and mitigations

## M6/M7 observed application limits

Local image/model/detector acceptance and published app protocol checks pass;
they do not prove a rendered browser layout or physical camera/media delivery.
Desktop/browser helper failed before initialization. The developer subsequently
confirmed all webcam checklist items passed, including incoming counters, changing
labels, hand states and Stop/restart. Numeric live FPS and ICE details remain
unmeasured. Local ICE uses no external STUN/TURN by default. Investigate
browser diagnostics/project logs without firewall/global-policy changes.

The .97 threshold and known-class benchmark are unchanged. Unknown false acceptance
is still 34% on the source-domain negative sample; the interface discloses this.
Per-frame processing time/throughput exclude camera/network/browser latency.
Webcam images stay transient; only counters/prediction metadata persist per session.

## M4/M5 measured limitations

Known-class test accuracy is .991111 on stored landmarks; it is not end-to-end
webcam accuracy. Threshold .97 rejects only .66 of 400 held-out source-domain
unknown hands, leaving .34 false acceptance. No reliable open-set claim; display
unknown/low confidence separately and evaluate live behavior in later milestones.
No-hand/multi-hand/invalid states are explicit runtime outputs. Physical webcam
remains unverified. Aspect/orientation/source-label and perceptual-duplicate limits
from M2/M3 remain. Repeated validation comparisons create selection optimism;
single frozen test result and complete comparison logs are preserved.

Selected logistic state avoids support examples, but custom-license learned-weight
classification is unresolved. Keep export private; retain attribution, license,
disclaimers and changes for any approved release. Candidate RBF SVMs retain
transformed training rows; do not distribute them as unrestricted learned weights.
Joblib loads trusted local outputs only, with checksum/schema/dependency checks.

## M2/M3 observations — December 13, 2026

Completion update: acquisition recovered and all ZIP CRCs passed. The 27-image
diagnostic passed fixed criteria, with one original no-hand result; representative
nine-class indexed overlays were reviewed. Sampling retained 14,400 isolated hands.
This closes the bounded M2/M3 data gate, not global detector reliability, pixel-isotropic
aspect correction, physical camera delivery or final model publication. Final actual
results supersede the in-progress risk wording below.

Official object-storage access has shown intermittent DNS failures and slow
transfers. Resume preserves the ETag-validated prefix/chunks; HTTP retries are
bounded. Cached small-range reads avoid repeated tiny requests for streaming JSON.
No mirror or alternate dataset is silently substituted. Acquisition/compatibility
remain blocked until actual completion; infrastructure tests cannot close them.

The annotation schema inspected lacks image dimensions and explicit handedness.
Versioned features therefore apply neither aspect correction nor handedness
normalization; both paths preserve image-normalized xy and signed orientation.
This limits invariance to camera aspect ratio and mirror changes. The same-image
gate and future validation performance must assess suitability; 21-point counts
alone do not establish parity. The single-hand filter can introduce selection
bias; report exclusions and retained subjects per class, rather than claiming all
source labels are equally supported. Annotation-only duplicate checks cannot
rule out perceptually duplicate original images.

Public model classification remains uncertain under the custom license. A
same-version adapted-material license with attribution/notices is a plausible
compliant path, subject to actual artifact review. Public source code/aggregate
reports do not authorize redistributing feature rows or personal images.

M1-R update: Docker Linux/WSL2 is explicitly approved as the primary execution environment. This is a supported environment choice, not a change to Windows Application Control. Native evidence remains historical and blocked. Docker's VM has about 3.7 GiB: run large workers/notebooks separately, stream future datasets, cap threads and avoid global configuration changes. PyPI connectivity caused the interrupted build to fail; bounded retries and build-only caches reduce repeated downloads without changing the lockfile. Browser-to-container ICE connectivity remains a separate manual risk; a 200 response cannot prove camera frames. See [recovery evidence](../reports/evidence/m1-docker-runtime.md).

Recovery outcome: Docker infrastructure passed all 30 tests and explicit runtime/persistence/authentication checks. This closes the primary execution-environment blocker for future approved work, while the unchanged native Windows environment is still blocked. The 2.44 GB development image and build cache consume disk; no automatic pruning is authorized. Apt packages are not snapshot-pinned. Physical media delivery, HaGRID geometry and public model/feature publication remain open gates.

M1 update: the English dataset license has been read; academic local reuse is viable under its custom grants. The remaining legal uncertainty concerns classification/publication of features and trained artifacts. MediaPipe local smoke use is supported by model-specific and test-package Apache-2.0 notices. See [license review](third-party-licenses.md). Historical M0 statuses in the table below are superseded by this update and [M1 evidence](../reports/evidence/m1-environment.md). Actual HaGRID same-image parity and physical webcam behavior remain separate gates.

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

## M1 observed blocker (supersedes planning status above)

Local Windows Application Control blocked MediaPipe's libmediapipe.dll and SciPy's `_slsqplib` native extension. Actual WebRTC/PyAV import outcomes are in M1 test evidence. Dependency resolution/integrity passing does not establish native execution. Do not disable security policy; obtain trusted administrator/vendor review or an explicitly approved suitable environment, then rerun the failed tests and detector probe. This is a **BLOCKED local M1 runtime gate**, not an optional webcam-only warning. Browser automation also failed at sandbox-helper initialization, so HTTP/server tests do not count as frontend or physical webcam verification. The private draft PR preserves work without claiming local acceptance.
