# Engineering instructions

Project: Route Academy AI & Machine Learning Diploma, project 3.7. Developer: Ibrahem Ashraf Shaldoum. Individual project approved by academy (user-provided information).

- Current milestone: M4/M5 accepted for local use; M6/M7 explicitly approved. Branch `feature/m6-m7-gesture-application` from exact accepted `f5bbfff91c8c33adb074a52a61d37b2d3eb21b09`. Integrate GestureAI image/live inference only; never retrain, recalibrate, change threshold/features or repeat final evaluation. M8/M9 remain unauthorized. Draft PR targets the training branch. Model artifacts stay private/untracked and outside builds. Physical webcam is a separate manual gate. Never merge or change visibility.
- M6/M7 local execution completed with 77 passing tests, actual fixture/model/detector and published-app acceptance. Developer explicitly confirmed all physical webcam checklist items passed; record this as developer-reported, not independent agent observation. No numeric live FPS or screenshot collected. M5 artifact/notebook/test ledger hashes preserved. Await explicit M8/M9 approval.
- M4/M5 local execution completed: nine recovered experiments, grouped-calibrated logistic export, frozen threshold .97, one test evaluation, notebook 12 cells and 61 passing tests. Test access is closed to selection. Preserve `model/artifacts/m4-m5` and private negative fixtures; artifacts remain ignored and publication pending. Await explicit M6/M7 approval.
- M2/M3 execution now records PASS for data readiness in `reports/evidence/m2-m3-data-pipeline.md`: 14,400 hands, nine classes, 52 features, actual same-image diagnostic, executed notebook and 54 passing Docker tests. This is engineering evidence, not inferred user approval for M4/M5. Preserve private data and wait for explicit next-milestone authorization.
- Preserve completed work. Inspect actual files and Git status before edits; never perform destructive cleanup.
- Windows / PowerShell workspace: `D:\AI&MlL\real-time-hand-gesture-recognition`.
- Mandatory scope: static, single-hand gestures; image upload and live browser webcam; custom-trained classifier on pretrained landmark detection. Dynamic gestures are excluded.
- Never invent data counts, metrics, test outcomes, license permissions, or webcam verification. Distinguish observed evidence, upstream claims, assumptions, and proposed decisions.
- Seed 42. Preserve official subject splits; assert subject and sample separation. Fit preprocessing and tune models without test access.
- Training and inference must call the same versioned feature implementation. Initial proposal is 21 x 2 image-normalized points; do not silently add depth or handedness.
- All notebook imports belong in the first code cell. Final notebook must execute top to bottom with saved outputs.
- Use modular Python and meaningful automated tests for feature geometry, validation, split integrity, artifact round trips, and inference states. No full stack installation or training during M0.
- Never commit credentials, environments, raw datasets, personal webcam media, or unreviewed model assets. Dataset licenses and code licenses are separate.
- Unknown/low confidence and no-hand are distinct states. `no_gesture` denotes hands and must not mean no hand.
- Optional features must not delay mandatory delivery. Target December 13, 2026; submit before December 16, 2026 (Africa/Cairo).
- See [decision log](docs/decision-log.md), [acceptance criteria](docs/acceptance-criteria.md), and [M0 evidence](reports/evidence/m0-discovery.md).
- M1 approved stack: Python 3.12.10, uv, local `.venv`, CPU-first MediaPipe Tasks, scikit-learn and Streamlit-WebRTC. Use `uv sync --locked --group dev`; exactly one OpenCV provider (contrib).
- Historical M1 boundary: tiny synthetic infrastructure fixtures only. M2/M3 now authorize official HaGRID annotations and small permitted image samples, preprocessing and EDA; no classifier training, tuning, final UI or cloud deployment.
- Development repository is private. M2/M3 branch: `feature/m2-m3-data-pipeline`, based exactly on accepted foundation `6a774aa386038f60492ec99dfa4a5e376c495d6d`. Commit/push and open a PR targeting `feature/m1-project-foundation`; do not merge either PR, change main or change visibility.
- Review [third-party licenses](docs/third-party-licenses.md) before acquiring/releasing payloads. Untracked, hash-pinned smoke assets are retrieved separately; never commit webcam media.
- M1-R: Docker Linux on the existing authorized WSL2 backend is now the approved primary runtime. Preserve native Windows `.venv` and all M0/M1 evidence; stop unnecessary native troubleshooting. No Windows security/global Docker/WSL settings may be weakened or bypassed.
- Use the dedicated `route-gesture` Compose project and [Docker setup](docs/docker-setup.md). Non-root, CPU-first, scoped mounts and localhost-only browser ports; notebook/worker opt-in. Do not prune, remove unrelated resources, mount the Docker socket, use privileged containers or run all memory-heavy services together.
- Recovery acceptance uses `docker compose run --rm worker python -m scripts.docker_smoke`; preserve outputs under reports/evidence/docker. Physical camera and HaGRID same-image parity are separate unverified gates until observed. Use the opt-in `compose.data.yaml` source mounts for M2/M3 without rebuilding the accepted dependency image.
