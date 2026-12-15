# Reproducible environment

M1-R update: the user approved Docker Linux/WSL2 as the primary environment. Use [Docker setup](docker-setup.md); the native Windows instructions below are preserved for historical reproducibility, not a recommendation to continue native troubleshooting. Existing dependency versions and lockfile are unchanged. Docker acceptance results live separately in [recovery evidence](../reports/evidence/m1-docker-runtime.md).

Approved interpreter: CPython **3.12.10**, Windows AMD64. Environment: project-local `.venv`; manager: uv **0.13.7**. No global interpreter/package change is required. Use the project root as working directory.

Local acceptance is currently **BLOCKED** by Windows Application Control on native modules. The commands below reproduce the resolved environment; they do not promise that this machine's policy will permit detector, classifier or PyAV execution. See [runtime feasibility](runtime-feasibility.md). No security-policy change is part of setup.

```powershell
uv venv --python 3.12.10 .venv
uv sync --locked --group dev
uv run --locked python -c "import sys; print(sys.executable); print(sys.version)"
uv pip check
```

On the discovery machine, Python's launcher did not enumerate its installed interpreter. If uv cannot locate it, use the verified full path instead:

```powershell
uv venv --python 'C:\Users\DELL\AppData\Local\Programs\Python\Python312\python.exe' .venv
```

`.python-version` pins the patch version; pyproject constrains Python to 3.12. uv.lock is the authoritative universal resolution; the installed platform-specific subset is recorded in [installed package evidence](../reports/evidence/m1-installed-packages.json). Windows and Linux are tested in CI; Linux-specific success is claimed only after hosted results. Do not install both OpenCV contrib and another OpenCV provider. Latest-version metadata alone is not compatibility evidence; see the actual checks in [M1 evidence](../reports/evidence/m1-environment.md).

Linux additionally needs EGL/GLES native runtime libraries (`libegl1`, `libgles2` on Ubuntu); the CI workflow installs them based on the actual missing-libEGL failure. CPU inference does not remove every native graphics-library linkage from the MediaPipe wheel.

## Export and dependency inspection

```powershell
uv export --locked --all-groups --no-emit-project --format requirements-txt --output-file requirements.txt
uv pip check
uv tree --locked
uv run --locked python -m scripts.environment_inventory
```

For an existing clean Python 3.12 environment, `uv pip sync requirements.txt --require-hashes` can use the hashed export; preferred setup remains uv sync. Do not regenerate dependency versions casually; modify pyproject intentionally, resolve, regenerate the export, and rerun smoke tests. Optional Plotly/XGBoost were deferred. No TensorFlow, PyTorch or CUDA was added to the project.

## Notebook kernel

```powershell
uv run --locked python -m ipykernel install --prefix .venv --name gesture-project --display-name "Gesture project (.venv)"
uv run --locked jupyter kernelspec list
uv run --locked jupyter lab
uv run --locked python -m scripts.check_notebook
```

The prefix confines the named kernel installation to `.venv`, rather than changing the user's global kernels. Choose that kernel in Jupyter. The executable printed inside a notebook must match the project interpreter. The smoke executor additionally supplies the exact current interpreter to KernelManager, so a globally registered python3 cannot silently supply the wrong environment. All imports in the smoke notebook are in its first code cell. This is not the final academic notebook.

## Runtime and checks

```powershell
uv run --locked python -m scripts.fetch_smoke_assets
uv run --locked python -m scripts.probe_detector
uv run --locked streamlit run app.py --server.address 127.0.0.1 --server.headless true --browser.gatherUsageStats false
```

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
```

Run the Streamlit command in a dedicated terminal; stop with Ctrl+C. Asset retrieval is separate, uses authoritative URLs and SHA-256 verification, and downloads under 8 MB combined. Without those resources detector integration skips explicitly; CI retrieves them. No HaGRID download or physical webcam is required for automated tests.

Repository setup initially hit Git's owner mismatch between the sandbox account and the user. Session commands used `git -c 'safe.directory=D:/AI&MlL/real-time-hand-gesture-recognition' ...` for this exact path only; no global wildcard trust exception was set. A normal clone owned by the developer should not require this workaround.
