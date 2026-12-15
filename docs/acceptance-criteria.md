# Acceptance criteria

## Final delivery — December 15, 2026

M8/M9: 77 regression tests passed without skips; notebook has 12 sequential saved
code-cell executions, zero errors and all imports in the first code cell. Accepted
notebook/model/manifest/test-ledger hashes are unchanged. CPU fixture wall latency
median 30.91 ms, p95 39.25 ms; classifier file 54,962 bytes. No training or repeated
final-test evaluation. Physical webcam acceptance remains developer-reported, with
no measured live FPS. M10/M11 are explicitly authorized; publication/integration
results are recorded in [final delivery](../reports/evidence/final-delivery.md).
Earlier authorization boundaries below are historical.

## M6/M7 current application gate

M6: actual trusted-model and detector integration, shared features, all output
states and overlays implemented/tested. Reviewed thumb fixture recognized as like,
blank as no_hand. Seven GestureAI pages implemented; actual container health,
HTTP, published WebSocket page sessions and WebRTC declaration passed. Private
model/policy hashes verified unchanged. Streamlit rendering tests cover available/
unavailable states and navigation. **Physical camera checklist: PASS, developer
reported**: "Camera works: all listed checks pass" after the explicit counter,
prediction, no-hand/two-hand, Stop/restart checklist. Browser helper could not
initialize, so visual browser verification is not independently claimed. Numeric
live FPS/ICE details unmeasured. Full Docker regression: 77 passed with zero skips;
Ruff and 144-package integrity passed. M6/M7 PASS with these evidence limits and retained
open-set/publication limitations. M8/M9 remain unauthorized.

## M4/M5 — December 13, 2026

**PASS for local training/evaluation/export; WARN for public artifact delivery and
open-set limitations.** Nine interrupted-session experiments hash-verified/reused;
three subject-grouped calibrated finalists compared; logistic selected by a
pre-test near-tie/row-retention/size rule. Model/policy frozen before one final
evaluation. Test macro F1 .991111; known coverage .952, accepted accuracy .998599;
held-out unknown rejection .66. Private export and roundtrip verified. Full notebook
12 cells, zero errors and no identifiers in outputs. 61 Docker tests passed,
including all existing 54; dependency integrity and Ruff passed. Model publication
review and physical webcam remain separate gates. M6/M7 require explicit approval.
See [evidence](../reports/evidence/m4-m5-model-training.md).

## M2/M3 current gate — December 13, 2026

M1-R is accepted and M2/M3 explicitly authorized by the attached request. The
historical M1 statements below do not revoke this approval. Final M2/M3 status
must be taken from [actual evidence](../reports/evidence/m2-m3-data-pipeline.md).
Required: complete hash/CRC-verified acquisition; measured valid data and taxonomy;
subject/sample/duplicate isolation; actual same-image compatibility and visual
review; shared-feature tests; reproducible artifacts; aggregate EDA and executed
notebook. Unit tests alone do not establish a training-ready dataset. Raw rows,
private media and identifiers stay ignored. Physical webcam and final model
publication remain independent gates. M4/M5 still require explicit approval.

Observed completion: **PASS for M2/M3 data readiness**. 281,190 candidate records
scanned; 214,201 eligible after validation/quarantine; 14,400 selected across nine
classes (10,800/1,350/2,250). Selected isolation checks all zero. Same-image diagnostic
passed on 27 originals (26 single-hand, one no-hand); nine representative indexed
overlays reviewed. Shared 52-feature exports verified. Notebook eight code cells
executed with zero errors and no identifier outputs. Fifty-four Docker tests passed
without skips. Aggregate figures/metrics saved. No M4/M5 execution is implied.

## M0 verification on December 12, 2026

| Criterion | Result | Evidence |
| --- | --- | --- |
| Workspace inspected | PASS | Empty directory; no Git repository; evidence report |
| Environment inventory recorded | PASS | CPU/RAM/GPU/disk, interpreter and tools in evidence report |
| Academic requirements recorded | PASS | requirements.md A1–A9 |
| Dataset investigated using authoritative sources | PASS | dataset-discovery.md S1–S5 and direct bounded probes |
| Access and license status documented | WARN | Archive accessible; exact English license terms unreviewed |
| Practical training approach | PASS (design) | modeling-strategy.md; annotation-only route |
| Leakage prevention | PASS (design) | Subject groups, frozen partitions and duplicate checks |
| Training/inference consistency addressed | WARN | Shared 2D contract defined; source coordinate parity pending |
| Webcam feasibility and risks documented | PASS (research only) | architecture.md; no live verification claimed |
| Architecture defined | PASS (design) | architecture.md |
| Milestones and acceptance defined | PASS | roadmap.md and this document |
| All 13 requested files exist | PASS | Local file audit in evidence report |
| Internal consistency reviewed | PASS | Status, classes, features, boundaries and links checked |

**M0 overall: WARN.** A viable path exists, but unresolved license, geometry and runtime gates prevent unconditional PASS. M0 was subsequently reviewed and accepted by the user; M1 was explicitly authorized. The table above preserves the M0 assessment.

## M1 acceptance (December 12, 2026)

| # | Criterion | Actual result |
| --- | --- | --- |
| 1–5 | M0 preserved/committed, Git initialized, private remote verified, baseline SHAs equal, M1 branch | PASS; baseline 4a8059e8f80afa698ac710c726cb30626ff0a13e |
| 6 | Python 3.12.10 environment functional | PASS for interpreter; native runtime limitations below |
| 7–8 | Dependency resolution and integrity | PASS; 148 lock entries, 144 installed Windows distributions; uv pip check passes |
| 9 | All mandatory imports | FAIL where native imports are blocked; see test XML |
| 10–11 | Structure and Jupyter execution | PASS; saved infrastructure notebook, exact .venv interpreter |
| 12 | Detector initialization and hand extraction | BLOCKED locally by Application Control; licensed assets available but no landmarks observed |
| 13 | Streamlit local server | PASS for startup and HTTP 200; browser/streaming acceptance not implied |
| 14 | Webcam feasibility documented | PASS for documentation; actual frontend/physical capture UNVERIFIED |
| 15 | Dataset/model licenses reviewed | PASS for actual text review; derived-artifact publication uncertainty retained |
| 16 | Automated smoke tests pass | FAIL locally; failures retained rather than skipped; exact results in M1 evidence |
| 17–19 | Ruff, CI workflow, reproducible instructions | PASS for local Ruff and created workflow/docs; hosted outcome separate |
| 20 | No secrets/data/restricted assets committed | Candidate audit passed; payload exclusions verified; staged audit and commit file list required for preservation |

**M1 overall: BLOCKED for local runtime acceptance.** Native runtime failures require approved environment/policy remediation; they are not downgraded to a hardware-only webcam warning. See [M1 evidence](../reports/evidence/m1-environment.md) for actual failures, preservation and hosted results. No M2 authorization is inferred.

## M1-R recovery acceptance

**PASS for Docker Linux infrastructure; physical webcam remains a manual gate. Native Windows remains BLOCKED.** See [actual evidence](../reports/evidence/m1-docker-runtime.md).

| Gate | Observed result |
| --- | --- |
| Authorized WSL2/Linux Docker runtime | PASS; existing desktop-linux backend, no global policy/config changes |
| Image build and non-root start | PASS; pinned Python/uv, UID 1000, scoped mounts and localhost ports |
| Dependency integrity and complete tests | PASS; 144 distributions, one OpenCV provider; 30/30 tests, zero skips (original 29 preserved) |
| MediaPipe hand/blank/mirror detection | PASS; actual 21x3 landmarks, Right/Left mirror outputs, blank=0 |
| Synthetic sklearn fitting/inference/serialization | PASS; infrastructure fixture only, no gesture metrics |
| PyAV/WebRTC/Jupyter | PASS in Linux; imports, notebook execution and authenticated notebook API |
| Streamlit real script session | PASS; HTTP/health 200, WebSocket completion, component initialized |
| Persistence and permissions | PASS; non-root writes survive down and fresh worker; original hashes unchanged |
| Reproducible commands and preservation | PASS; Docker setup/evidence, Windows environment preserved |
| Security settings unchanged | PASS; no weakening, no privileged container/socket/GPU or public ports |
| Physical browser webcam and ICE/media | MANUAL GATE; backend success is not physical-frame evidence |

M2 remains unstarted; a new approval is required. Subsequent milestone gates below remain future requirements.

## Later milestone gates (not executed)

- M1: Python/Windows dependency resolution and import smoke tests succeed; exact versions locked; no secrets/raw data tracked; CI configured.
- M2: license obligations recorded; class definitions visually checked; valid sample/subject counts measured; official split contamination checks pass; annotation dimensions and runtime coordinate contract verified. No unknown class count claimed prematurely.
- M3: EDA saved; transformer tests cover translation/scale behavior, degenerate/nonfinite inputs, orientation preservation and source/runtime fixtures.
- M4: dummy and at least two trained models compared; tuning and grouped CV completed with training-only fitted transforms and reproducible settings.
- M5: frozen final evaluation includes required metrics and limitations; exported pipeline reloads with matching predictions and schema metadata.
- M6: zero-hand, rejected, recognized, malformed and multi-hand conditions produce documented outputs; shared features are identical to training.
- M7: upload and live webcam actually tested on Windows/browser; overlays and scores work; stop/restart and denied camera permissions handled; no-hand is distinct from unknown. Snapshot-only capture fails this gate.
- M8: meaningful tests pass; CPU latency and model size measured; app remains usable during capture.
- M9: all imports in first notebook code cell; clean execution saved with EDA, preprocessing, comparisons, tuning/CV, evaluation and export. README instructions independently repeated.
- M10: public repository reachable; licenses/attributions and contributions complete; no raw data/private media/secrets; deployment URL only if real.
- M11: every mandatory academic and functional requirement evidenced; remaining limitations disclosed; optional features cannot compensate for missing mandatory ones.

Numeric goals in evaluation-strategy.md are proposals, not new academic pass criteria. Future changes require dated decision-log entries.
