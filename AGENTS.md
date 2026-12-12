# Engineering instructions

Project: Route Academy AI & Machine Learning Diploma, project 3.7. Developer: Ibrahem Ashraf Shaldoum. Individual project approved by academy (user-provided information).

- Current milestone: M1 explicitly approved after M0 was accepted with WARN. Execute foundation work only; do not begin M2 without explicit approval.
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
- M1 may use tiny synthetic infrastructure fixtures, not project model training. No HaGRID archive downloads, final preprocessing, tuning, final UI or cloud deployment.
- Development repository is private. Work on `feature/m1-project-foundation`; preserve main's M0 baseline. Commit/push and open a PR as authorized, but do not merge or change visibility.
- Review [third-party licenses](docs/third-party-licenses.md) before acquiring/releasing payloads. Untracked, hash-pinned smoke assets are retrieved separately; never commit webcam media.
- M1-R: Docker Linux on the existing authorized WSL2 backend is now the approved primary runtime. Preserve native Windows `.venv` and all M0/M1 evidence; stop unnecessary native troubleshooting. No Windows security/global Docker/WSL settings may be weakened or bypassed.
- Use the dedicated `route-gesture` Compose project and [Docker setup](docs/docker-setup.md). Non-root, CPU-first, scoped mounts and localhost-only browser ports; notebook/worker opt-in. Do not prune, remove unrelated resources, mount the Docker socket, use privileged containers or run all memory-heavy services together.
- Recovery acceptance uses `docker compose run --rm worker python -m scripts.docker_smoke`; preserve outputs under reports/evidence/docker. Physical camera and HaGRID same-image parity are separate unverified gates until observed. M2 remains unauthorized.
