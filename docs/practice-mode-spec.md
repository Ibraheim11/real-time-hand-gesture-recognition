# Gesture Practice Mode — proposed feature

This is a specification, not an implemented feature. Reconcile the deployed source before modifying application code.

Users select a gesture supported by the active model, see a short instruction, and receive immediate recognized/unknown/no-hand feedback. The target and current prediction are visibly distinct. Practice is optional and does not affect classifier decisions, thresholds or academic evaluation.

## State and behavior
- Use the active model's own label mapping; never assume academic and hosted labels are interchangeable.
- Count success only after a continuous run of recognized target predictions; reset the run on unknown, wrong gesture, missing or multiple hands, processing error, stop, or target change.
- Count each completed attempt once; require release/reset before another success.
- Keep only session-local counters and prediction metadata, no images or video.
- Provide accessible text status, keyboard-selectable controls, responsive layout, and clear camera-permission guidance.
- Explain that confidence is not a guarantee of correctness; no webcam accuracy claims.

## Tests
Synthetic sequences: correct hold, interrupted hold, wrong gesture, repeated frames after success, target change, stop/restart, unknown and multiple hands. Manual checks: browser camera permissions, mobile layout, image/snapshot/live workflows, no stale prediction. Preserve academic and cloud behavior outside the feature.
