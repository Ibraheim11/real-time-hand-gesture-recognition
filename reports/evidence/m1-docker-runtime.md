# M1-R Docker / WSL2 recovery evidence

Date: December 12, 2026, Africa/Cairo. **M1-R infrastructure status: PASS**, with physical webcam/Windows-to-container media as a separate manual gate. No M2, HaGRID acquisition or gesture-model training. Native Windows remains **BLOCKED** and its environment/evidence are preserved; successful Docker Linux acceptance does not change Windows policy.

## Recovered checkpoint and preservation

Resumed the interrupted `docker compose --progress plain build app`, not M0/M1. Branch was `feature/m1-project-foundation`, HEAD `8b8fa5397c870263329f466b70b1c1e95f459dc0`; the six recovery implementation files and host inventory existed. Recovered session 14894 output established a failed build: PyPI connection timeout fetching locked OpenCV, exit 2. No project image/container existed. Previous apt/base layers were available; no reset, rebase, force push, prune or unrelated cleanup occurred.

Remote main remained `4a8059e8f80afa698ac710c726cb30626ff0a13e`; feature remote matched expected HEAD. PR #1 was private, draft, open and unmerged; previous hosted Windows/Ubuntu checks were successful. Original `.venv`, uv.lock, requirements.txt, M0/M1 reports, test XML and notebook were hashed in [host-inventory.json](docker/host-inventory.json); preservation checks matched before recovery acceptance. Old reports are historical evidence, not overwritten with Linux successes.

## Host/runtime inventory

- Docker Engine/client 29.9.3 (client build 5457199), Compose v5.7.0, context desktop-linux; Docker Desktop CLI 4.99.0.
- WSL 3.0.5.0; Ubuntu and docker-desktop running as WSL version 2; kernel 6.18.58.1-microsoft-standard-WSL2. WSL1 unavailable message is irrelevant to the working WSL2 backend.
- Docker OS linux, architecture x86_64, 8 CPUs, MemTotal 3,998,904,320 bytes (~3.724 GiB). Initial WSL memory available ~2,780 MiB; swap 1,024 MiB. Workspace disk ~157 GiB free.
- Existing four unrelated containers were left running and untouched. Initially ports 8501/8888 were free; unrelated apps used 18000/18081. No global Docker/WSL/Windows security setting changed.
- Authorized by the user's explicit Docker/WSL2 primary-environment decision, subject to existing policies. No new system components installed.

## Image provenance and build

Official Docker Library Python `3.12.10-slim-bookworm`: index digest `sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db`; linux/amd64 manifest `sha256:97983fa8cc88343512862c62307159a82261c3528dc025f79e5a3f7af43e50b4`. Registry annotations identify docker-library/python revision 90aa427282f3f8283652c97011a511a77ea699b8. Astral uv 0.13.7 index digest `sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490`. Tags/digests were verified with `docker buildx imagetools inspect` against official registries and retained in Dockerfile.

The resumed build uses unchanged uv.lock, bounded HTTP timeout/retries, four concurrent downloads and a BuildKit-only cache. The first connection failure is retained above. A separate unprivileged Python-image network probe returned HTTPS 200 from PyPI and HTTP 206 for 1 KiB from the exact OpenCV wheel URL. Its temporary project/network was removed without touching other resources. No proxy, TLS validation or security policy was weakened. The installer later reported successful wheel downloads; final outcome is recorded in the completion section.

Image excludes Windows `.venv`, Git/credentials, raw data, smoke payloads and old evidence through an allowlisted build context. Runtime assets are separately retrieved or reused and hash-verified. Native Linux libraries: EGL/GLES, GL/GLib, PortAudio. User is non-root, capabilities dropped, no-new-privileges, no Docker socket, host networking, GPU/CUDA or privileged mode. Dedicated Compose project `route-gesture`; app localhost 8501, optional authenticated notebook localhost 8888, one-off worker. UID/GID can match Linux bind ownership without global permission changes.

An unmounted image audit verified excluded payloads absent and UID 1000; app/acceptance/notebook/test/lockfile source hashes matched the final workspace. See [image audit](docker/image-audit.json). The temporary audit network and the project network were removed after validation; the approved smoke-assets volume and all bind outputs were retained.

## Validation commands and evidence destinations

```powershell
docker compose config --quiet
docker compose --progress plain build app
docker compose run --rm worker python -m scripts.docker_smoke
docker compose up -d --wait app
docker compose --profile notebook up -d --wait notebook
docker compose --profile notebook --profile tools down
```

The acceptance wrapper runs dependency integrity, complete mandatory imports/tests, Ruff, actual synthetic sklearn fitting/prediction/Joblib reload, detector geometry/mirror/blank probes, Jupyter execution with its exact Linux interpreter and a real Streamlit script session. The original 29 tests remain; one additional receive-counter concurrency/privacy test is included. Skips prevent wrapper acceptance. Synthetic fixture results are not gesture metrics.

Evidence is scoped to `reports/evidence/docker`: tests.xml, installed-packages.json, detector.json, notebook.json, infrastructure-smoke.ipynb, streamlit.json and acceptance.json when successfully generated. The synthetic artifact is ignored under model/artifacts; a data/processed sentinel verifies persistence without acquiring data. Old reports and the Windows notebook stay unchanged. Auth tokens are never written to tracked evidence.

Resource limits: app 1 GiB, notebook 1.5 GiB, worker 2 GiB, each 2 CPUs, BLAS/OpenMP one thread. Run heavy services separately on the 3.7 GiB VM. System packages are not apt-snapshot pinned; this is a development image, not a public production image.

## Browser/media distinction

HTTP/health 200 and WebSocket script completion prove backend operation only. Component declaration verifies initialization, not rendered frontend or ICE/media delivery. No personal camera media is retained. Windows Chrome/Edge must open localhost:8501, Start, grant permission, then refresh **Frames received by Python** and observe increasing count. The counter stores only an integer, passes through the frame and is guarded by a lock. Bridge ICE candidates may not be reachable from the Windows browser; physical streaming remains unverified until tested. No USB passthrough is needed. See [exact manual steps](../../docs/docker-setup.md).

## Completion checkpoint

The resumed build completed successfully; final source was incorporated through a cached rebuild. Built local image `route-gesture-foundation:m1r`, inspected ID `sha256:5c5aa58d46f5548e4f786c3505d9320ed6b68931e0d6d68b4960ff61211a6fa7`, reported size **2,435,277,038 bytes** (~2.27 GiB), Linux amd64, configured user gesture. See [image identity](docker/image.json). This development image includes notebook and test tooling, not only the app. Download/install took about 12 minutes on the observed slow network; a cached dependency reinstall required about 19 seconds. Base/system layers and BuildKit wheel cache were reused; no `--no-cache` or prune.

`docker compose run --rm worker python -m scripts.docker_smoke` completed **PASS**, running UID 1000 and `/opt/venv/bin/python`, CPython 3.12.10 on Debian bookworm/glibc 2.36 and the WSL2 kernel. **144 installed distributions**, all compatible; exactly one OpenCV provider. [Full inventory](docker/installed-packages.json) retains exact versions/dependencies. Ruff lint and format both passed. [Tests](docker/tests.xml): **30 passed, 0 failed, 0 errors, 0 skipped**, 50.04 seconds (XML 50.030). Original 29 checks are intact; the additional test validates thread-safe counter behavior and absence of retained frames.

[Detector probe](docker/detector.json): actual initialization and one hand on the 406x382 RGB official fixture; **21 landmarks × 3 dimensions**, finite coordinates, index order wrist=0 through pinky tip=20. Original handedness Right (0.98355), mirrored Left (0.97494). Blank fixture: **0 hands**; wider canvas: 1 hand. Wrist x changed ~0.639 to ~0.325 when canvas width doubled, consistent with image-normalized x. Detector logged a NORM_RECT/IMAGE_DIMENSIONS warning; preserve it as a runtime limitation, not evidence of HaGRID parity. Same-image HaGRID comparison remains M2-only.

Actual synthetic Logistic Regression fit, prediction, pipeline serialization and reload completed (`synthetic-serialization-ok`); persisted artifact is ignored under `model/artifacts/m1r-synthetic.joblib`. These are infrastructure checks, not gesture-classifier metrics. A fresh worker after shutdown loaded it and predicted [0,1] on its tiny fixture.

[Notebook result](docker/notebook.json): existing source notebook executed with the exact Linux interpreter, every cell succeeded, and outputs were saved separately in [Linux notebook](docker/infrastructure-smoke.ipynb). First code cell contains all imports. Original Windows notebook hash unchanged. The kernel emitted a local unencrypted-TCP warning; no public kernel listener was configured. Notebook service was separately started and healthy: authenticated API 200, token_enabled=true, UID 1000; Windows host login 200 and unauthenticated API **403**. No token was printed or written to evidence. [Service evidence](docker/jupyter-service.json).

[Streamlit worker session](docker/streamlit.json) and [published app session](docker/published-app-session.json) completed without exception and declared `streamlit_webrtc.component.webrtc_streamer`; camera_error=false, unavailable-model warning present. App container became **healthy**; Windows-host `/` and `/_stcore/health` both **200**, health `ok`, published only at 127.0.0.1:8501. A real WebSocket session ran through that published port. Browser automation initialization again failed with the sandbox-helper setup error before opening a surface. **Rendered frontend, physical frames and Windows-browser ICE/media connectivity remain UNVERIFIED**, not failed or passed. Manual steps are in docker-setup.md.

Sampled resources (not peaks): worker ~719.8 MiB/2 GiB, 94.39% CPU; app after script session ~119.5 MiB/1 GiB, 0.77% CPU; notebook ~76.16 MiB/1.5 GiB. No heavy services were intentionally kept running together. All project app/notebook services were stopped and removed with ordinary Compose down; named smoke-assets volume and bind data retained. A fresh one-off worker verified persisted data sentinel, notebook output and synthetic artifact. [Persistence evidence](docker/persistence.json) includes file hashes and original_hashes_preserved=true. Unrelated four containers remained untouched. No webcam media, credentials or restricted payloads belong in the commit.

M2 is **technically ready for approval using Docker**, but not started or authorized. Remaining gates: actual browser camera/ICE test, HaGRID coordinate/label/split validation and public derived-artifact review. Git/hosted-CI results for the recovery commit are reported on PR #1 and in the final report, rather than assuming the earlier hosted run validates new Docker files.
