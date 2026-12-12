# M0 discovery evidence

Research/report date: December 12, 2026, Africa/Cairo. **Overall WARN.** This is an evidence record, not a claim of a working ML system.

## Workspace inspection

Confirmed path: `D:\AI&MlL\real-time-hand-gesture-recognition`. Initial `Get-ChildItem -Force` returned no entries. `rg --files -g AGENTS.md` found no instructions in the workspace. `git status --short` reported not a Git repository. No existing work was removed. Git was not initialized; no remote was created.

## Environment inventory (direct observations)

| Item | Result |
| --- | --- |
| OS | Microsoft Windows 11 Pro, version 10.0.26300 |
| CPU | Intel Core i5-10300H @ 2.50 GHz, 4 cores / 8 logical processors |
| RAM | 8,373,600,256 bytes total (~7.80 GiB); 1,903,932 KiB free at observation (~1.82 GiB), fluctuates |
| GPU | NVIDIA GeForce GTX 1650, reported AdapterRAM 4,293,918,720 bytes; Intel UHD Graphics also present |
| Disk C | 189,424,316,416 bytes free (~176.41 GiB) |
| Disk D (workspace) | 169,603,018,752 bytes free (~157.96 GiB) |
| Python | 3.12.10, AMD64 / 64-bit, C:\Users\DELL\AppData\Local\Programs\Python\Python312\python.exe |
| Python launcher | Available, but `py -0p` said no installed Pythons; PATH python works. Python 3.11 not discovered |
| pip / uv | pip 25.0.1; uv 0.13.7 |
| Other managers | conda, poetry and pipenv not found on PATH |
| Git | 2.56.0.windows.4 |
| GitHub CLI | 2.105.0; authenticated as Ibraheim11 using keyring, HTTPS |

Sandbox initially denied CIM hardware queries and outbound GitHub access; approved read-only checks outside the sandbox succeeded. Initial CLI output incorrectly suggested an invalid token alongside a socket-denied error. The successful external check supersedes that diagnosis. No credential values are retained in this report. No CUDA or GPU execution test occurred.

## Connectivity and metadata evidence

Official GitHub README and downloader accessible through web research. Direct HTTPS metadata calls to GitHub API, PyPI, SberCloud annotation storage and Google model storage succeeded outside the sandbox. Browser retrieval of the English license PDF failed; file existence and URL were confirmed via GitHub API. No end-to-end data download reliability or webcam connectivity is inferred.

Annotation HEAD: HTTP 200; Content-Length 719041314; Accept-Ranges bytes; Last-Modified Tue, 24 Sep 2024 15:36:29 GMT; ETag dce88057a11a665ec53ef1ac9bf2acd4-138. ZIP suffix range returned HTTP 206, Content-Range bytes 718910242-719041313/719041314. Central directory: 121 entries; 12,356 bytes, offset 719,028,936; total uncompressed member bytes 4,248,754,505.

Second bounded probe: repeated 128 KiB directory read, 30-byte local header, then 1,850,659 compressed bytes for validation like.json. Decompressed size 11,150,497 matched metadata; parsed member contained 3,000 records. Only one record's schema/shape was inspected, with 21x2 points for its hand and a present user_id. No subject IDs, demographic attributes, images or annotation rows were written to disk; final test content was not read. This does not establish global annotation validity or subject disjointness.

Model HEAD: official float16/1 hand_landmarker.task returned HTTP 200, 7,819,105 bytes, range support. Asset not downloaded; license-specific review remains open. Exact URLs and source references are in docs/dataset-discovery.md and docs/architecture.md.

## Current package metadata (observed, not a lockfile)

Read-only PyPI JSON queries inspected release version, Requires-Python, distribution filenames and dependencies. No packages were installed and no solver/import compatibility test occurred.

| Package | Observed release | Relevant metadata |
| --- | --- | --- |
| mediapipe | 1.4.0 | py3 Windows amd64 wheel; depends on opencv-contrib-python; Requires-Python not set in queried metadata |
| scikit-learn | 1.10.0 | Python >=3.12; cp312 Windows amd64 wheel |
| streamlit | 1.68.0 | Python >=3.11; NumPy <3; Pandas <4 |
| streamlit-webrtc | 0.79.1 | Python >=3.10; aiortc >=1.14, av >=15.1 |
| numpy | 2.5.5 | Python >=3.12; cp312 Windows amd64 wheel |
| pandas | 3.1.2 | Python >=3.11; cp312 Windows amd64 wheel |
| opencv-python | 5.1.0.95 | Windows abi3 wheel; not proposed alongside contrib variant |
| matplotlib | 3.11.2 | Python >=3.11; cp312 Windows amd64 wheel |
| seaborn | 0.13.2 | Python >=3.8; integration with latest Pandas/Matplotlib untested |
| joblib | 1.6.0 | Python >=3.10 |
| jupyter | 1.1.1 | Metapackage; transitive resolution pending |
| pytest | 9.2.0 | Python >=3.10 |
| av | 19.1.0 | Python >=3.12; cp312 abi3 Windows amd64 wheel |
| aiortc | 1.17.2 | Python >=3.11; av >=14,<20 |

Source URLs follow `https://pypi.org/pypi/<package>/json` and public project pages, including [MediaPipe](https://pypi.org/project/mediapipe/), [scikit-learn](https://pypi.org/project/scikit-learn/), and [streamlit-webrtc](https://pypi.org/project/streamlit-webrtc/). [MediaPipe setup guide](https://ai.google.dev/edge/mediapipe/solutions/setup_python) documents Windows x86_64 support. Wheel presence is not proof of full dependency compatibility. Prefer Python 3.12; M1 must resolve exact packages, choose one OpenCV provider, verify native imports and camera dependencies, and lock the tested set. Earlier compatible releases remain a fallback if needed; do not blindly pin all observed latest releases.

## M0 output verification

Created the 13 requested Markdown files: AGENTS.md, README.md, CONTRIBUTIONS.md; docs/requirements.md, architecture.md, dataset-discovery.md, modeling-strategy.md, evaluation-strategy.md, roadmap.md, acceptance-criteria.md, risks-and-mitigations.md, decision-log.md; and this report. Completion audit using the installed Python standard library returned: required files 13; Markdown files 13; audit errors []. It checked existence, nonempty contents, local Markdown link targets and paired code fences. Internal review checked that Python recommendation, 2D schema, nine candidate labels, WARN status, and M0-only boundary agree across documents.

Not performed: environment creation, installs, full archive/image downloads, global data statistics, training, model evaluation, inference implementation, webcam testing, notebook execution, Git initialization, remote creation or publication. No software test suite exists yet; M0 validation is documentation and bounded discovery only.

## Readiness and approval

Ready for M1 **planning approval**, with a viable CPU-first path. Unresolved gates: exact dataset/model asset rights, source/runtime coordinate parity, complete dependency resolution, actual webcam acceptance, and schedule feasibility. M1 can establish the environment while M2 remains conditional. Do not proceed without explicit approval as required by the user's M0 execution boundary.
