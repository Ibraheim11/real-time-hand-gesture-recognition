# Real-Time AI Hand Gesture Recognition System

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
