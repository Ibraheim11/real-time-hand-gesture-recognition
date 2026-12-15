# Docker Linux development (M1-R)

## Approved M2/M3 source overlay

M2/M3 now reuse this accepted image and lockfile. Add `-f compose.yaml -f
compose.data.yaml` for the worker to see new source/tests/configuration without a
rebuild. Source/test/script mounts are scoped and writable for Ruff; preprocessing
and config mounts are read-only. Limits, non-root user, security options and existing
data/report mounts are inherited unchanged. No complete-repository or socket mount.
See [data commands](dataset-validation.md). M1 acceptance outputs remain untouched;
new test outputs use `reports/evidence/docker/m2-tests.xml`.

Docker Linux containers on the existing authorized Docker Desktop WSL2 backend are the primary execution environment. Native Windows `.venv` and its blocked-runtime evidence remain preserved. This is infrastructure only: no HaGRID acquisition, gesture training or final UI.

## Build and one-off acceptance

From the project root in PowerShell:

```powershell
docker compose config --quiet
docker compose build app
docker compose run --rm worker python -m scripts.docker_smoke
```

The shared image uses the official `python:3.12.10-slim-bookworm` image pinned to index digest `sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db`; its linux/amd64 manifest is `sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4`. uv 0.13.7 is copied from Astral's image pinned to `sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490`. Both were checked with `docker buildx imagetools inspect` against the official registries. Python dependencies use the unchanged uv.lock, not newly guessed versions. Debian runtime libraries include EGL/GLES, GL, GLib and PortAudio. Apt repositories are not snapshot-pinned; future system-package revisions may differ even with the Python base pinned.

Package downloads have bounded retries/timeouts and a BuildKit cache outside the final image. The first interrupted build later failed on a PyPI connection timeout; resume with normal `docker compose build app`, not `--no-cache` or prune. The development image includes Jupyter/test tools intentionally; it is not a minimized public deployment image.

## App and manual browser camera gate

Check port 8501 is free, then:

```powershell
docker compose up -d --wait app
docker compose ps
docker compose logs --tail 50 app
```

Open **http://localhost:8501** in Windows Chrome/Edge. Confirm the unavailable-final-model warning. Click Start and grant camera permission yourself. Audio is disabled. Wait for moving preview frames; click **Refresh frame count** and confirm **Frames received by Python** increases. Preview alone does not verify server-received media. Click Stop, refresh the count and verify it stops increasing; test restart once. No labels or confidence should appear; no frame is stored. The counter is thread-safe and retains only an integer.

The browser is the camera client; no USB device or host camera is passed into Linux. HTTP/WebSocket success and component declaration do not prove ICE/media connectivity. Docker bridge candidates may be unreachable from Windows depending on Docker Desktop networking. If preview or count stalls, inspect browser WebRTC diagnostics and project logs, record ICE states/candidate connectivity and stop; do not expose host ports globally or weaken firewall/security settings. TURN or a specifically approved networking adjustment may be needed later. This remains a manual gate until actual incoming frames are observed.

## Notebook (only on demand, authentication retained)

Stop the app first if memory is tight. Check port 8888 is free:

```powershell
docker compose stop app
docker compose --profile notebook up -d --wait notebook
docker compose exec notebook jupyter server list
```

Open the token-bearing localhost:8888 URL shown privately by the last command. The token is a credential: do not paste it into Git, evidence or chat. Jupyter generates authentication by default; this project never sets an empty token or password. Login is localhost-only. Use the Python kernel from `/opt/venv/bin/python`. Notebook root is `/workspace`; saved notebooks under `/workspace/notebooks` persist to the host. Generated acceptance outputs are saved separately under `reports/evidence/docker` so the original Windows notebook is not overwritten.

```powershell
docker compose stop notebook
```

## Worker, logs and safe shutdown

```powershell
docker compose run --rm worker python --version
docker compose run --rm worker uv pip check
docker compose run --rm worker python -m scripts.fetch_smoke_assets
docker compose run --rm worker python -m pytest -q --junitxml=reports/evidence/docker/tests.xml
docker compose run --rm worker python -c "from pathlib import Path; from scripts.check_notebook import execute_smoke_notebook; print(execute_smoke_notebook(Path('reports/evidence/docker/infrastructure-smoke.ipynb')))"
docker compose logs --tail 50 app
docker compose --profile notebook --profile tools down
```

`down` is scoped to the dedicated `route-gesture` project. Do not add `--volumes`, run system prune, or stop unrelated projects. Host bind mounts preserve data, artifacts, notebooks and evidence; the named smoke-assets volume also survives normal down. Third-party assets are retrieved after build, not baked into the image. The image build context is allowlisted; no Windows environment, Git credentials, raw data or private media are sent.

The worker runs only for its command. App limit: 1 GiB; notebook: 1.5 GiB; worker: 2 GiB; each at most 2 CPUs, with BLAS/OpenMP limited to one thread. With ~3.7 GiB in Docker's VM, run expensive workers and notebooks separately. No GPU/CUDA, privileged mode, host network or Docker socket mount. Services run UID/GID 1000 by default and drop capabilities. On a Linux host, build/run with LOCAL_UID and LOCAL_GID set to that host user's numeric IDs for bind permissions; CI does this without changing global ownership/settings. Windows Docker Desktop handles the Windows bind shares. No global `.wslconfig` or Docker setting is changed.

See [actual recovery evidence](../reports/evidence/m1-docker-runtime.md) for observed results, sizes, resource measurements and unresolved gates. Rebuild after changing source because source code is copied into the image rather than mounting the entire repository.
