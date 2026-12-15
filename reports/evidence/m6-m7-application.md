# M6/M7 GestureAI acceptance — December 13, 2026 (Africa/Cairo)

**PASS for M6 inference and M7 local application, with physical webcam acceptance
explicitly attributed to the developer.** Public artifact release/deployment and
M8/M9 remain unauthorized. No training, calibration, threshold/schema/taxonomy
change or final-test reevaluation occurred.

## Baseline and model

Created `feature/m6-m7-gesture-application` from exact accepted M4/M5
`f5bbfff91c8c33adb074a52a61d37b2d3eb21b09` with an initially clean worktree.
Model SHA-256 remains
`4304fa74b6f7609b010c12b974a0df39c9aa87de80bdf58a527404534ae13a83`;
54,962 bytes. Manifest SHA-256 remains
`7565669792e88542fdfecb540f7f48fdcba0513db118876ba2de2c856075a413`.
Both hashes are pinned and checked against the accepted freeze **before** trusted
Joblib loading. Schema/version/class-order/sklearn/threshold checks remain. The
52-feature shared implementation and .97 confidence policy are unchanged.
Actual accepted private model/detector are used locally; no user model upload exists.

## Implemented behavior

- Seven pages: Overview, Live Recognition, Image Recognition, Gesture Library,
  Model Performance, How It Works, About. Navy/cyan/electric-blue visual system,
  responsive columns, sidebar navigation, developer/academy branding. No private
  source photos; gesture guidance uses simple icons and descriptions.
- Real image decoding, MediaPipe detection (up to two hands), z discard, original
  full-image xy coordinates, shared preprocessing, calibrated prediction/rejection,
  skeleton/label overlay and measured per-stage timing. EXIF display orientation
  applied before both preview/detector; no extra mirror/handedness/aspect/smoothing.
- Distinct recognized/unknown/no_hand/invalid_landmarks/multiple_hands/invalid_input/
  model_unavailable states. Unknown text is explicit. Blank/multi-hand results do
  not fabricate labels/confidence. Corrupt/missing model fails gracefully.
- Upload policy: still JPEG/PNG/WebP, <=10 MiB, <=12M pixels, <=4096 per side.
  Decode before inference, decompression limits, no disk storage or image cache.
- Session-owned live detector and serialized processing. No Streamlit UI calls
  from video callbacks. Last-frame coalescing and one-frame receiver; stale arrivals
  counted. No retained frame arrays/history/recording. Receive/processed/dropped
  counters, server throughput and prediction metadata only. Detector closes on
  track end/navigation; restart creates fresh processor. Audio disabled, unmirrored
  input/preview. UI stats update once per second while playing or manually.
- Benchmark pages load actual aggregate reports only. 99.11% benchmark accuracy
  is not webcam accuracy; classifier benchmark is not end-to-end latency. 66%
  unknown rejection and 34% false acceptance remain visible. No page trains models.

## Actual runtime and fixtures

Reuses accepted `route-gesture-foundation:m1r`; no dependency/image rebuild or native
Windows Python. `compose.application.yaml` mounts actual source/report files;
running container source SHA was compared with the current host source. App/model
mounts read-only (Docker inspect verified). No model binaries enter the build
allowlist. Port only `127.0.0.1:8501`, non-root, unchanged resource/security limits.
Sampled app memory ~332 MiB/1 GiB (not peak). Unrelated containers untouched.

`scripts.application_smoke` used the separately reviewed Apache-2.0 MediaPipe
thumb_up.jpg (not HaGRID test data): **recognized like, confidence 0.977892**,
one detected hand. Blank returned no_hand, no label/confidence. Annotated image
shape/overlay verified without publishing the fixture. The final-test access ledger
hash was unchanged. See `docker/m6-inference.json` for exact measurements.

After three warmups, 30 fixture-processing calls:

| Scope | Median ms | p95 ms |
| --- | ---: | ---: |
| Detector | 23.134 | 24.416 |
| Shared features + classifier | 2.000 | 2.229 |
| Full local processing including overlay | 25.504 | 26.966 |

Offline fixture throughput 39.21 frames/s by median processing time. Separate 100
warmed calibrated probability calls on the same fixture: median 1.486 ms, p95
2.102 ms. These are CPU fixture benchmarks, **not physical-webcam FPS or browser
end-to-end latency**. No final test samples were accessed.

Actual app container healthy; Windows-host HTTP / returned 200 and health returned
200/ok. Real published WebSocket script sessions completed for Overview, Live,
Image and Performance, with trusted model available. Live declared the real WebRTC
component. `docker/m7-published-app.json` records this; it is not screenshot/media
proof. The MediaPipe NORM_RECT warning remains disclosed; observed aiortc/libvpx
unused-option warning did not prevent the developer-confirmed stream operation.

## Physical camera and browser evidence boundary

Both desktop and browser automation tools failed **before** initialization with
`helper_unknown_error: setup refresh had errors`. No browser screenshot or independent
visual verification is claimed. Streamlit rendering/navigation is tested separately.

The developer was asked to open Chrome/Edge localhost, Start/grant permission,
observe received/processed counters, changing supported labels/confidence, remove
hand, show two hands, Stop/restart. Their exact reply:

> Camera works: all listed checks pass

Record `docker/m7-manual-webcam.json`: **PASS_DEVELOPER_REPORTED**. This supports
functional incoming media and the listed hand/cleanup behaviors, not specific ICE
candidate states, numeric live counters, live FPS, accuracy or independent agent
observation. No personal media collected/stored. Local ICE has no external STUN/TURN
by default; safe diagnostics are in docs/application-guide.md.

## Automated evidence and preservation

Existing 61 tests retained; obsolete no-model assertions now test the available or
unavailable production contract without removing no-fabrication coverage. New
tests cover hash-before-deserialization, decode/EXIF/animation/limits, BGR/RGB,
xy-only extraction, real detector with synthetic classifier (CI distinction), all
states/overlay behavior, concurrent counter/snapshot behavior, stale-frame dropping,
cleanup/restart, availability rendering/navigation and benchmark values. CI uses
synthetic model fixtures; local smoke explicitly uses the real private classifier.

First full run: 73 passed, two AppTest harness path failures. Corrected absolute
entrypoint resolution; targeted rendering tests passed. **Final full suite: 77
passed, zero failures/errors/skips, 63.96 seconds**. Ruff lint and formatting passed.
Results are recorded in `docker/m6-m7-tests.xml` and the verification summary.
All 144 installed packages passed dependency integrity.
Accepted notebook/M0–M5 evidence and single final-test ledger are preserved.

Exact startup:

```powershell
docker compose -f compose.yaml -f compose.application.yaml up -d --no-build --wait app
```

App remains available at http://localhost:8501 for local use. Stop only this service
with the matching `stop app` command when finished. No publication, merge or
repository visibility change. Final commit/PR/exact-commit hosted CI are recorded
on the draft PR and in the final response. Ready for **M8/M9 approval**, with
open-set, publication and independent visual/numeric-live-measurement limits retained.
