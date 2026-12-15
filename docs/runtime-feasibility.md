# M1 runtime feasibility

M1-R update: Docker Linux on the existing WSL2 backend is the approved recovery route. Its actual runtime results are separate from the historical Windows failures below: see [Docker evidence](../reports/evidence/m1-docker-runtime.md). The smoke app includes a synchronized frame counter that retains no images; a manual browser test must show this counter increasing before physical media success can be claimed. A new concurrency/privacy test supplements the original 29 tests; no baseline check was removed.

M1 is infrastructure only: no final feature pipeline, trained gesture classifier or recognition UI exists. Exact outcomes are recorded in [M1 evidence](../reports/evidence/m1-environment.md) and the test XML; do not infer live behavior from package imports.

## Local Windows observations

- Python 3.12.10 runs from `.venv`; Jupyter executed a notebook with that exact interpreter and all imports in the first code cell.
- uv resolved the dependencies and its integrity check passed with one OpenCV contrib provider.
- The separately retrieved detector and hand fixture passed SHA-256 checks. MediaPipe Tasks imports, but loading its native `libmediapipe.dll` failed with **WinError 4551: Application Control policy blocked this file**. Signature inspection reported that this DLL is not digitally signed. Detector initialization, image decoding through MediaPipe, hand extraction, mirroring and no-hand output were therefore **not verified locally**.
- SciPy's basic linear algebra worked, but a deeper import needed by Logistic Regression stalled and ultimately reported that Application Control blocked `_slsqplib`. The tiny synthetic pipeline cannot be called successful on this machine. Test subprocesses have explicit timeouts so blocked native loads fail visibly and do not prevent unrelated checks.
- Final import checks also reported Application Control blocking PyAV's `_bundle` (therefore streamlit-webrtc) and scikit-learn's `_libsvm_sparse` during the synthetic fixture. These are mandatory runtime failures, not missing-camera warnings. The app startup test passes because it renders an explicit unavailable-camera error; that does not mean the WebRTC component initialized.
- A pre-existing global pytest temporary directory was inaccessible; tests now allocate fresh scratch directories under ignored workspace `tmp/`. This fixes the test-directory issue, not the native-library blocks.
- Streamlit started on 127.0.0.1:8501; `/` and `/_stcore/health` returned HTTP 200 (health body `ok`). Browser automation could not start because its sandbox helper failed, even after a reset/retry and native-tool fallback. HTTP success does not prove the WebRTC frontend rendered or physical frames arrived.

No Windows security setting was changed or file unblocked. A trusted policy administrator/vendor must resolve approved native-package execution or an approved environment must be used. Do not disable Application Control as a project setup step. Hosted CI on Windows/Linux is separate evidence and does not resolve this local machine's policy.

## Landmark contract: specification versus observation

The [official task documentation](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) describes 21 landmarks per hand, image-normalized x/y, wrist-relative z, world landmarks and handedness. Index order is wrist 0; thumb 1–4; index 5–8; middle 9–12; ring 13–16; pinky 17–20. These are upstream specifications until a successful runtime run is recorded. Our probe checks the actual enum, point shape/finite coordinates, blank scene, mirrored fixture and a padded wide canvas once the detector can load.

HaGRID's M0 sample was 21x2. Runtime's 21x3 can supply x/y only; depth and world coordinates must not silently enter training features. Full-image versus crop mapping, width/height normalization, aspect-ratio effects, mirroring, exact index preservation, hand-to-label alignment and annotation generator/model versions require same-image HaGRID evidence in M2. Matching array dimensions alone is insufficient. The hand fixture is not a HaGRID image and cannot establish parity. No final preprocessing implementation exists yet.

## Precise physical camera test (pending developer action)

1. From the project root, run `uv run --locked streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false`.
2. Open `http://localhost:8501` in a local Chrome or Edge window. Confirm the M1 smoke-test title and the explicit unavailable-model warning.
3. Confirm the camera component's Start button renders with no Streamlit exception. Click Start and grant camera permission yourself if requested; audio must remain disabled.
4. Observe changing physical camera frames for at least ten seconds. Move a hand in/out of view. This M1 preview intentionally produces no gesture labels or confidence values.
5. Click Stop; confirm capture stops and the camera indicator clears. Restart once. Record browser/version, whether frames appeared, and stop/restart results; do not save or publish footage.
6. Test denying camera permission and record the displayed error. If localhost works but remote streaming fails later, investigate HTTPS and STUN/TURN; remote deployment is outside M1.

Until this observation exists, actual webcam verification is **UNVERIFIED**. No browser permission was accepted automatically. Server-side camera capture and snapshots are not substitutes for live browser webcam acceptance.

## Automated and hosted checks

The initial hosted run revealed a Linux EGL dependency, an incorrect enum import in the smoke probe and AppTest's mock-session incompatibility with streamlit-webrtc. These were corrected rather than hidden. The app check now launches the actual server, requests a real local WebSocket script session, checks its warning/exception/component deltas and cleans up the process. Local execution recorded a clean script completion with the explicit native-dependency camera error. This strengthens backend evidence while still making no browser rendering or physical-frame claim. Linux runners install libegl1/libgles2. See the M1 evidence follow-up for initial and subsequent CI status.

`uv run --locked pytest -q` checks mandatory imports, numeric/DataFrame/image operations, synthetic serialization, a Jupyter kernel, explicit disabled prediction behavior, the app startup contract and detector integration. Imports and the synthetic training subprocess are bounded. Missing smoke assets skip the detector test explicitly; with present-but-blocked assets it errors, not skips. CI retrieves only the reviewed hash-pinned assets and must not use secrets, HaGRID archives or physical webcams. The final hosted status must be read from the PR checks, never inferred from workflow creation.
