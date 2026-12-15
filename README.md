# GestureAI

**Real-Time Intelligent Hand Gesture Recognition**

Route Academy AI & Machine Learning Diploma — project 3.7.

Original academic development: Ibrahem Ashraf Shaldoum. Mohamed Hisham Qassim directed subsequent AI-assisted engineering. Attribution and pending team approval are documented in [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

## Current baseline (December 16, 2026)

- Public source: [repository](https://github.com/Ibraheim11/real-time-hand-gesture-recognition) and [v1.0.0 release](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/releases/tag/v1.0.0).
- Academic runtime: custom calibrated Logistic Regression, nine static single-hand classes, 52 features, threshold 0.97. Private classifier and dataset are not included in the public checkout.
- Hosted demonstration: [GestureAI](https://gestureai-ibraheim.streamlit.app/), a separate pretrained MediaPipe demonstration, not the academic classifier. Its deployed revision and live behavior have not been independently verified in this review.
- Recorded academic held-out landmark accuracy: 99.11%; macro F1: 0.991111; unknown rejection: 66%. These are not webcam or hosted-demo accuracy figures.
- Historical CI run [49548197839](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/actions/runs/49548197839): 95 tests passed per Windows, Ubuntu and Docker environment according to the inspected audit. Fresh branch checks are in [integration verification](docs/integration.md).
- Preserve the frozen model, thresholds, final-test ledger, notebook and academic evidence. Do not redistribute private data or weights without authorization and license review.

See [model card](docs/model-card.md), [local application guide](docs/application-guide.md), [cloud deployment notes](docs/streamlit-cloud.md), and [third-party notices](THIRD_PARTY_NOTICES.md).

## Run the integration branch

Use Python 3.12.10 and uv. Browser tests use Node 22. Run from the repository root.

```powershell
uv sync --locked --group dev
uv run --locked python -m scripts.fetch_smoke_assets
uv run --locked python -m scripts.prepare_demo
uv run --locked streamlit run demo.py --server.address 127.0.0.1
```

Preparation verifies the public detector, thumb-up example and pretrained demo bundle. No HaGRID or academic weight downloads occur. Open Live Recognition, try the official example, then choose a practice target. Stop clears the preview. Snapshot and Image Recognition process stills on the server.

For the academic app use `uv run --locked streamlit run app.py --server.address 127.0.0.1` or the [Docker workflow](docs/application-guide.md). Academic recognition requires an authorized installation with the accepted private export under `model/artifacts/m4-m5/export`. The public checkout still shows the library, methods and recorded performance. Never run training or evaluation to start the app.

See [integration notes](docs/integration.md) for classes, privacy, tests, deployment and A1–A9.

## Historical delivery README (preserved for provenance)

The following is the original milestone record. Status statements and counts below describe their respective historical checkpoints; the current baseline above takes precedence.


**Real-Time Intelligent Hand Gesture Recognition**

Ibrahem Ashraf Shaldoum — AI Engineer

Route Academy AI & Machine Learning Graduation Project

**Public source delivery:** [repository](https://github.com/Ibraheim11/real-time-hand-gesture-recognition)
and [v1.0.0 release](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/releases/tag/v1.0.0).
PRs #1–#4 merged after passing checks. Anonymous repository access and the public
notebook hash were verified. Trained weights and dataset files remain private;
this public checkout does not include a ready-to-use classifier or hosted demo.

M6 image inference and the GestureAI application are implemented. M8/M9 final
verification passed: 77 tests, preserved executed notebook and frozen artifacts.
See the [final delivery record](reports/evidence/final-delivery.md) and
[academic checklist and presentation](docs/final-submission.md).
The local
Docker app serves seven pages: Overview, Live Recognition, Image Recognition,
Gesture Library, Model Performance, How It Works and About. Dark navy/cyan styling,
responsive columns and local assets; no external font or image service needed.

The frozen calibrated Logistic Regression model recognizes nine static single-hand
poses from the same versioned 52-feature implementation used in training. Uploads
are decoded in memory with size/pixel limits. Live WebRTC processes original RGB
frames, overlays landmarks/labels and exposes server counters, processed FPS and
detector/classifier timings. Audio and recording are disabled. Unknown, no hand,
invalid landmarks/input, multiple hands and unavailable model are distinct states.

**Observed:** real private-model + MediaPipe inference on the reviewed thumb fixture
returned `like`, confidence 0.97789; blank returned `no_hand`. Published app health,
HTTP and real WebSocket sessions passed. **The developer confirmed every physical
webcam checklist item passed**, including increasing counters, changing predictions,
no-hand/two-hand states and Stop/restart. This is developer-reported evidence;
the agent could not independently inspect the browser. No screenshot or numeric
live FPS is fabricated. See the manual evidence record in the application report.

## Run the current application (PowerShell)

Use the accepted local image and existing ignored model export. From this workspace:

```powershell
docker compose -f compose.yaml -f compose.application.yaml up -d --no-build --wait app
docker compose -f compose.yaml -f compose.application.yaml ps
```

Open **http://localhost:8501** in Windows Chrome/Edge. Select **Live Recognition**,
Start and grant camera permission. Confirm **both received and processed counters
increase**, show gestures, remove the hand, show two hands, Stop and restart. Preview
alone is insufficient. See [application guide](docs/application-guide.md) for the
exact acceptance and safe ICE diagnostics. The app is localhost-only and does not
change firewall/WSL settings. Stop with:

```powershell
docker compose -f compose.yaml -f compose.application.yaml stop app
```

No private classifier is shipped in Git or built into the image. Missing or altered
trusted artifacts disable recognition gracefully. Local model-generation history
and commands are in [model training](docs/model-training.md); do not retrain the
accepted model or reevaluate test data for app startup. [Model card](docs/model-card.md)
documents the exact classifier and limitations. A later release needs separate
artifact-license review and authorization.

Offline test accuracy **99.11%**, macro F1 **0.99111**; these are stored-landmark
benchmarks, not webcam accuracy. Threshold stays **0.97**. Unknown rejection is
**66%**, with **34% false acceptance** on the small held-out source-domain negative
sample; confidence is not proof an input belongs to the supported taxonomy.

New checks use the existing runtime and synthetic CI fixtures; real local inference
acceptance uses the separate reviewed MediaPipe fixture, never the final test set:

```powershell
docker compose -f compose.yaml -f compose.application.yaml run --rm worker python -m scripts.application_smoke
docker compose -f compose.yaml -f compose.application.yaml run --rm worker python -m pytest -q --junitxml=reports/evidence/docker/m6-m7-tests.xml
```

[M6/M7 evidence](reports/evidence/m6-m7-application.md) ·
[Accepted M4/M5 evidence](reports/evidence/m4-m5-model-training.md) ·
[Third-party notices](THIRD_PARTY_NOTICES.md). Repository remains private; no PR is
merged at the historical M6/M7 checkpoint. Final delivery and publication of source,
notebook and aggregate results are now authorized. Model weights, dataset rows and
private media remain excluded. No cloud application deployment is claimed.

## Historical M1 README (preserved)

The following describes the foundation milestone only. Its no-model statements,
native setup and camera-preview startup are historical; use the current commands above.

**M1-R runtime recovery: PASS for Docker Linux infrastructure (30 tests passed).** Docker Linux on WSL2 is the approved primary environment; native Windows remains blocked and preserved. Physical webcam/ICE validation remains a manual gate. See [Docker setup](docs/docker-setup.md) and [recovery evidence](reports/evidence/m1-docker-runtime.md). No final gesture model exists.

```powershell
docker compose build app
docker compose run --rm worker python -m scripts.docker_smoke
docker compose up -d --wait app
```

Open `http://localhost:8501`. Start the camera manually, grant browser permission, then refresh **Frames received by Python** to verify incoming frames; preview alone is insufficient. No video is stored. For authenticated Jupyter on demand: `docker compose --profile notebook up -d --wait notebook`, then privately inspect its token with `docker compose exec notebook jupyter server list`. Stop project services with `docker compose --profile notebook --profile tools down` (no `--volumes`).

Route Academy AI & Machine Learning Diploma project **3.7**, developed individually by **Ibrahem Ashraf Shaldoum**.

The planned system uses pretrained MediaPipe hand detection and a custom-trained static gesture classifier. Mandatory inputs are uploaded images and live browser webcam video, with landmark overlays, labels, confidence, low-confidence rejection, and a separate no-hand state.

**Status: M1 BLOCKED for local runtime acceptance; no trained gesture model or final recognition UI.** Windows Application Control blocks required MediaPipe, PyAV and scikit-learn/SciPy native modules on this machine. Dependency resolution and integrity pass, but this is not yet a working local recognition environment. M0 was accepted with WARN. Development repository: [Ibraheim11/real-time-hand-gesture-recognition](https://github.com/Ibraheim11/real-time-hand-gesture-recognition), private until final publication review. M1 changes are isolated on `feature/m1-project-foundation` and must not be merged without approval. See [M1 evidence](reports/evidence/m1-environment.md) for actual checks and limitations.

## Dataset and proposed approach

HaGRIDv2-1M is the preferred candidate, using a bounded subset of its existing 2D landmarks. Its [official repository](https://github.com/hukenovs/hagrid) provides the annotation source. No full dataset was downloaded. Taxonomy, sample count, coordinate compatibility, and permitted redistribution remain conditional; see [dataset discovery](docs/dataset-discovery.md).

Approved stack: Python 3.12.10 and uv; MediaPipe Tasks, NumPy, Pandas, SciPy, scikit-learn, OpenCV contrib (sole provider), Matplotlib, Seaborn, Joblib, Jupyter, Streamlit, streamlit-webrtc, PyAV and Pytest. Exact resolution is in `uv.lock`; `requirements.txt` is a hashed export including development tools. No TensorFlow, PyTorch or CUDA stack is required.

## Development setup (PowerShell)

Run from the project root with Python 3.12.10 and uv installed:

```powershell
uv venv --python 3.12.10 .venv
uv sync --locked --group dev
uv run --locked python -c "import sys; print(sys.executable); print(sys.version)"
uv pip check
uv run --locked python -m ipykernel install --prefix .venv --name gesture-project --display-name "Gesture project (.venv)"
uv run --locked jupyter lab
```

Select the `Gesture project (.venv)` kernel. Explicit `uv run` avoids activation and PowerShell execution-policy changes. See [environment setup](docs/environment-setup.md) for the launcher-path fallback and export instructions.

## Smoke checks and camera preview

Read [third-party licenses](docs/third-party-licenses.md), then retrieve only the two small hash-pinned official smoke resources:

```powershell
uv run --locked python -m scripts.fetch_smoke_assets
uv run --locked python -m scripts.probe_detector
uv run --locked python -m scripts.check_notebook
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
uv run --locked streamlit run app.py --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false
```

Open `http://localhost:8501`. This is an **M1 camera-preview smoke app** with no gesture predictions. Start requests browser camera permission; audio is disabled and frames are not recorded. Actual physical webcam verification is separate from server/import tests; follow [runtime feasibility](docs/runtime-feasibility.md). Tests may explicitly skip the detector test if its separately retrieved assets are absent. CI retrieves the reviewed assets and requires no camera or secrets. `notebooks/infrastructure-smoke.ipynb` is infrastructure evidence, not the final academic notebook.

## Project documentation

- [Requirements](docs/requirements.md) and [acceptance criteria](docs/acceptance-criteria.md)
- [Architecture](docs/architecture.md), [modeling](docs/modeling-strategy.md), and [evaluation](docs/evaluation-strategy.md)
- [Roadmap](docs/roadmap.md), [risks](docs/risks-and-mitigations.md), and [decisions](docs/decision-log.md)
- [Discovery evidence and environment inventory](reports/evidence/m0-discovery.md)
- [Individual contributions](CONTRIBUTIONS.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md), [environment setup](docs/environment-setup.md), and [runtime feasibility](docs/runtime-feasibility.md)

Target completion: December 13, 2026. Submission: before December 16, 2026. Cloud deployment is optional; deployment link: unavailable.
