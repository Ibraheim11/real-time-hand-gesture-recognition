# Acceptance criteria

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

**Overall: WARN.** A viable path exists, but unresolved license, geometry and runtime gates prevent unconditional PASS. M0 is documented and ready for review; M1 is not authorized.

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
