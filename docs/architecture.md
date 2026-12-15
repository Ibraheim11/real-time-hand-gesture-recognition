# Proposed architecture and contracts

## M1-R execution environment update

The approved primary development runtime is a shared Docker Linux image on Docker Desktop's WSL2 backend. Compose isolates the Streamlit app, opt-in authenticated notebook and one-off worker under `route-gesture`. Python dependencies remain locked; data/artifacts/notebooks/evidence persist in scoped project mounts. Models/test images are retrieved separately, never embedded. The image runs non-root with dropped capabilities, no Docker socket and no GPU/CUDA; browser ports bind to Windows localhost only. See [Docker setup](docker-setup.md) and [observed recovery evidence](../reports/evidence/m1-docker-runtime.md). The original proposal below remains the eventual gesture architecture, not a claim of completed functionality. M1 verified licensed smoke asset use in clean hosted runtimes; M2 still must establish HaGRID parity.

Windows browser WebRTC provides camera input; no USB passthrough is required. HTTP and script sessions are distinct from ICE/media connectivity. The M1 smoke counter reports only received-frame count, with no image retention or predictions. Actual physical camera remains a manual gate until that count increases on observed live input.

```text
Image upload / browser WebRTC frames
  -> decode, size limits, RGB conversion, orientation handling
  -> MediaPipe Tasks Hand Landmarker (CPU, fixed asset hash)
  -> hand-count and finite-coordinate validation
  -> shared 2D feature transformer
  -> saved scikit-learn pipeline / custom-trained classifier
  -> confidence and validation-selected rejection threshold
  -> structured prediction -> label / score / overlay in Streamlit
```

## Feature contract (proposed, gated by M2)

Input is a finite float array `(21, 2)` in MediaPipe order: wrist 0; thumb 1–4; index 5–8; middle 9–12; ring 13–16; pinky 17–20. This ordering is the intended contract; its exact preservation in HaGRID must be checked. Use normalized full-image x/y at both stages only if M2 establishes that annotation coordinates use that convention. Ignore inference z and world coordinates. Store image dimensions when available; independently normalized axes distort Euclidean geometry when aspect ratios differ. Do not assume square images. If annotation geometry cannot be resolved, re-extract a licensed bounded image subset with the exact runtime detector.

Subtract wrist; divide both axes by the same scalar, proposed maximum wrist-to-landmark Euclidean distance, rejecting scale <= epsilon. Flatten in landmark-major x/y order (42 features). Preserve orientation: rotation invariance can erase thumbs-up versus thumbs-down. No handedness normalization initially because annotation handedness is not established. Evaluate reflection augmentation within training folds only if necessary. Optional distances/angles must be versioned and benchmarked after the baseline.

Persist feature schema/version, label order, detector version, asset SHA-256, transformation settings, classifier parameters, rejection threshold, dependency lock, split manifest hash and dataset provenance. Fitted scalers belong inside the serialized sklearn Pipeline; deterministic geometry is the same importable transformer in notebooks and runtime. Load only trusted Joblib artifacts.

## Runtime and modules planned for later milestones

Proposed modules: data validation and manifests, landmark adapter, feature transformer, training/evaluation, artifact loading, prediction state logic, and Streamlit UI. Tests cover each boundary. No modules exist yet.

Prediction result carries state, optional label and classifier confidence, reason, and landmarks. Zero hands -> no_hand; unsupported/malformed landmarks -> invalid input; multiple hands -> single-hand prompt; valid hand below threshold -> unknown; otherwise recognized. Detector confidence and classifier confidence must have distinct names. Scores are not guaranteed probabilities of correctness.

Use IMAGE mode for uploads and VIDEO mode with monotonic timestamps for streamed frames initially; LIVE_STREAM is an alternative after lifecycle testing. Each session owns detector state; frame callbacks avoid direct Streamlit UI writes, use synchronized result exchange, drop stale frames and release resources on stop. Never share mutable detector tracking state across users.

## Webcam feasibility and assets

[streamlit-webrtc documentation](https://github.com/whitphx/streamlit-webrtc) describes browser capture, threaded callbacks, secure contexts and STUN/TURN requirements. Use localhost on Windows for mandatory delivery; remote hosting needs HTTPS and may need TURN. Disable audio. `st.camera_input` takes snapshots and cannot satisfy live webcam acceptance. Server-side OpenCV camera capture cannot substitute for a remote client's browser camera. If WebRTC fails, diagnose permissions/firewall and retry localhost; a native capture utility may diagnose the camera but does not close the Streamlit requirement.

[MediaPipe Tasks documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python) defines the detector API. Candidate asset: [version 1 float16 bundle](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task), HTTP 200, 7,819,105 bytes by HEAD. Asset not downloaded or executed. [MediaPipe source code](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) has Apache-2.0 terms; do not infer that this alone settles every model asset's redistribution rights. Until the specific asset/model-card terms are verified, retrieve separately from its official URL in a later milestone and do not commit it.
