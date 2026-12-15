# Final delivery — December 15, 2026

User explicitly authorized M8–M11 and approved publishing the existing repository
and merging passing milestone PRs. Earlier milestone boundaries are historical.

## Observed local acceptance

- Scoped elevated `docker version`: client/server 29.9.3; Compose 5.7.0.
  The sandbox-only named-pipe denial is resolved using per-command escalation.
  No reinstall, global security change or environment recreation.
- `docker compose -f compose.yaml -f compose.application.yaml ps`: successful,
  initially no services. Documented `up -d --no-build --wait app` passed, healthy.
- Regression: **77 passed, zero skips**, 78.35 seconds; `docker/m8-tests.xml`.
- Repeated actual app acceptance: HTTP and health 200; successful Streamlit
  WebSocket sessions for Overview, Live Recognition, Image Recognition and Model
  Performance, trusted model available and WebRTC component declared. This does
  not constitute an independent physical-camera or visual-browser observation.
- Notebook audit: 12 sequential saved code executions, zero errors, all imports
  first cell, accepted SHA-256 unchanged. No notebook regeneration was needed.
- Trusted model, manifest and both final-test ledger copies unchanged; frozen .97
  threshold. No retraining, recalibration, model selection or final-test evaluation.
- Reviewed independent detector fixture recognized `like`; blank `no_hand`.
  Three warmups and 30 measured offline CPU frames: median **30.91 ms**, p95
  **39.25 ms**, including detector/classifier/overlay. Model file **54,962 bytes**.
  These are not webcam FPS or browser end-to-end measurements.
- See `docker/m8-m9-audit.json` for exact hashes and runtime metadata.
- Physical webcam: **PASS_DEVELOPER_REPORTED**, preserved from M7. No agent
  screenshot or numeric live FPS claimed.

## Publication review

Release is source, executed notebook, aggregate results, notices and evidence.
No raw annotations, source/diagnostic images, derived feature rows, private model
weights, detector binaries, environments or webcam media are released. Existing
ignore rules and build allowlist remain in force. Pattern-scan findings and
reachable-blob count are recorded in `publication-audit.json`; that scan has
explicit limits and is not a universal proof of absence of secrets.

Upstream HaGRID repository and MediaPipe license pages were rechecked during final
review. Existing custom dataset agreement interpretation and attribution remain;
no new permission to redistribute weights is claimed. No project code license is
invented on the developer's behalf. Public access does not itself grant reuse rights.
Public users can inspect results and run synthetic tests; reproducing training or
trained inference requires separately obtained private inputs and license review.

## Integration and submission

PRs #1–#4 were inspected: all existing Docker/Linux/Windows checks passed. Final
changes are validated before integration. The approved merge/publication actions
and anonymous URL verification will be appended after execution.

Submission target: https://github.com/Ibraheim11/real-time-hand-gesture-recognition
No cloud app URL, academy submission or developer rehearsal is claimed.

Academic checklist and speaker notes: `docs/final-submission.md`.
