# M2/M3 data pipeline evidence

Date: December 13, 2026 (Africa/Cairo). **PASS for M2/M3 data readiness.**
M4/M5 remain unauthorized. No classifier was trained.

## Final observed results (supersedes the historical checkpoint below)

- Official HaGRIDv2-1M annotation archive: 719,041,314 bytes; 121 ZIP members,
  4,248,754,505 uncompressed bytes; every member passed CRC. SHA-256:
  `ca27a177cc9f061e92d59f6a7d9b1b10fe2ee8289ab5f2068cde6ab197d2a286`.
  Source/version, exact URL/ETag and reviewed license hash are in aggregate metrics.
- Actually scanned 281,190 records across the nine candidate classes and all
  official partitions. This is not a global count of the entire 1M-image dataset.
  Each scanned record has the seven expected top-level fields; field presence is
  not assumed to establish valid hands. Validation passed 214,211 hands.
- Exclusions: 64,184 multi-hand/alignment ambiguity; 2,524 malformed landmark shapes;
  216 out-of-range coordinates; 54 landmark/box mismatches; one label mismatch.
  Total: 66,979. Ten further exact-duplicate rows were quarantined, leaving 214,201
  eligible hands. One raw and five normalized-feature duplicate groups overlap;
  precedence avoids double-counting rows. Source subject and sample overlap: zero.
- Final taxonomy and actual per-class selection:

| Meaning | Source label | Train | Validation | Test | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| Thumbs Up | like | 1,200 | 150 | 250 | 1,600 |
| Thumbs Down | dislike | 1,200 | 150 | 250 | 1,600 |
| Fist | fist | 1,200 | 150 | 250 | 1,600 |
| Palm | palm | 1,200 | 150 | 250 | 1,600 |
| Peace / Victory | peace | 1,200 | 150 | 250 | 1,600 |
| OK | ok | 1,200 | 150 | 250 | 1,600 |
| One | one | 1,200 | 150 | 250 | 1,600 |
| Call | call | 1,200 | 150 | 250 | 1,600 |
| Rock | rock | 1,200 | 150 | 250 | 1,600 |

- Total selected: 14,400; official train/validation/test: 10,800/1,350/2,250.
  Selected unique subjects: 4,607/375/676; each class has 769–926 selected training
  subjects. Selected subject, sample, raw-hash and feature-hash cross-split overlaps
  are all zero. No oversampling, fitted transformations or test-guided selection.
- Same-image diagnostic passed predefined criteria: 27 original validation images,
  26 single-hand detections and one no-hand. Point-error median/p95: 0.017681/0.053485
  annotation wrist-radius units. Shared-feature RMSE median/p95: 0.022463/0.081477.
  Crop-mapped/mirrored coordinate hypotheses had much larger median errors:
  0.313836/1.977070. Both runtime handedness outputs observed (12 Left, 14 Right).
- Twenty-six mirrored runtime checks: 24 single-hand, one no-hand, one multi-hand.
  Feature RMSE versus expected signed-x reflection: median/p95 0.030929/0.069072.
  No nontrivial EXIF orientation observed. Nine representative indexed overlays,
  one per class, were visually reviewed: meanings, ordering and full-image association
  are supported. This is bounded evidence, not exact or population-wide parity.
- Shared version `xy-wrist-maxradius-distances-v1`: 52 float32 features. No depth,
  inferred handedness, rotation or aspect correction. Per-image dimensions are
  absent from annotation rows; anisotropic normalized xy remains a limitation.
  The MediaPipe NORM_RECT/IMAGE_DIMENSIONS warning is retained as a limitation.
- Actual preparation repeated with identical three pending-artifact hashes. All
  six pending/feature artifact hashes and train/validation shared-feature examples
  verified. Numeric duplicates are checked, not perceptual original-image duplicates.
- Actual notebook: eight code cells executed top to bottom, zero errors, saved
  outputs; all imports in first code cell. Output audit found no selected sample/
  subject IDs. Four aggregate EDA figures saved: class/split, exclusion/coordinate,
  feature mean/std, and subject frequency. Individual skeletons/overlays stay private.
- Final Docker regression: **54 passed, 0 failed/errors/skips**, 45.575 seconds;
  repository-wide Ruff lint/format passed. Installed dependency integrity: 144
  compatible distributions. Tests include gated feature export and artifact reload.
- Sampled memory (not peaks): download ~30 MiB; image diagnostic ~309.5 MiB;
  regression worker ~219 MiB at one sample. Existing 2 GiB/2 CPU limits and one
  numerical thread retained. Slow DNS/truncated downloads recovered without losing
  valid progress. No full image archive, security changes or unrelated-resource removal.
- Licensing: viable local academic grants under the actual custom agreement;
  same-version adapted-material terms supply a plausible conditional model-release
  path. Actual learned-weight classification/notice review remains open. No raw
  or derived rows, subjects, original images, personal overlays or assets committed.
- Physical webcam: **NOT VERIFIED**. Public artifact release: separate review.
  **Ready for M4/M5 data use after separate explicit approval; no training started.**
- Implementation commit `418bd48d61a5d38770b192e486141fead78e08fa`; portability fix
  `c221bfa49ea2953a7ec7f45230fd0cc60e1e865a`. The latter passed hosted Windows,
  Ubuntu and Docker in [run 49038053949](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/actions/runs/49038053949).
  [Draft PR #2](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/pull/2)
  targets the foundation branch. Final evidence commit/CI are recorded on the PR
  and in the final response; prior CI does not prove a later commit passed.

The final sequential verification ran lint, formatting, all tests, reviewed feature
export, notebook execution, output/artifact audit and checkpoint with `check=True`.
A preparation rerun resets the ready marker; finish it before finalization/notebook.
Notebook kernel emitted its local unencrypted-TCP warning; no host notebook port
or public listener was configured. Main and foundation still match the protected
baseline SHAs. Exact next milestone action: await M4/M5 approval.

## Historical implementation checkpoint

The following was recorded during acquisition. Its pending statuses and resume
instructions are preserved as history and are superseded by the final results above.

## Preserved baseline and scope

M1-R accepted foundation: `6a774aa386038f60492ec99dfa4a5e376c495d6d`.
New branch: `feature/m2-m3-data-pipeline`, created from that exact commit with a
clean initial worktree. Main and existing foundation history are preserved.
GitHub inspection confirmed repository PRIVATE and PR #1 OPEN, draft, targeting
main from `feature/m1-project-foundation`. Neither merge nor visibility change
is authorized. No final model training, tuning, final UI or deployment performed.

The sandbox process helper failed to initialize. Commands therefore used the
approved elevated execution path. Git detected different workspace ownership;
Git operations use a command-scoped safe.directory for this exact workspace.
No global Git/security, Docker or WSL configuration was changed. Native Windows
Python and `.venv` are preserved and unused.

## Dataset and permission evidence

Source: official HaGRIDv2-1M (September 24, 2024 release), upstream master revision
`1f2ff7b2a6e648ad50328e565428bb1130cced01`. Official annotation URL is recorded in
`src/data/acquisition.py`. HEAD observed 719,041,314 bytes and ETag
`"dce88057a11a665ec53ef1ac9bf2acd4-138"`. The whole-archive SHA-256 and CRC result
remain pending until full acquisition completes. No complete image archive is
downloaded. Only capped ranges are used for original-image diagnostics.

The current official license PDF was retrieved: 157,632 bytes, expected SHA-256
`14f4845e9c8d3de875cbac4139491da368ab1040a7f565e02894477279134d22`.
The five-page custom agreement was reread before acquisition. Local academic
processing has a viable permission basis under its reproduction/adaptation/database
grants. A same-version custom-license path for possible adapted model weights is
plausible, but classification and the actual release artifact remain unresolved.
No express blanket model-distribution permission is invented. No feature rows,
original images, subject IDs or private overlays are published. See the expanded
license review and THIRD_PARTY_NOTICES.md for attribution and conditions.

## Implemented work and observed checks

- Reuses accepted `route-gesture-foundation:m1r` image and unchanged dependency lock;
  scoped source mounts avoid a local infrastructure rebuild. Worker Python observed
  as 3.12.10. `uv pip check`: all 144 installed packages compatible.
- Resumable ETag-pinned annotation downloader with bounded concurrency, preserved
  partial chunks, size budgets, SHA-256 and CRC validation. Unsafe archive paths,
  duplicate members and symlinks rejected; no filesystem extraction required.
- Incremental JSON parser, disk-backed audit, member-transaction resume, conservative
  single-hand validation, reason counts, subject/image/duplicate quarantine, seed-42
  subject-capped sampling and private split manifests implemented.
- Shared 52-dimensional features: 42 wrist-relative radius-normalized coordinates
  plus ten fingertip distances; version `xy-wrist-maxradius-distances-v1`.
  Both training and inference import the same implementation. Preserve orientation
  and mirroring; omit z/handedness/aspect correction. Dimensions are absent from
  source annotations, so pixel-isotropic geometry is not assumed.
- Same-image validation diagnostic implemented with fixed tolerances, original-image
  range reads, actual MediaPipe extraction, private visual overlays and aggregate
  quantitative report. One original `like` image visually inspected: the raised
  thumb and full-image annotation/runtime points overlap. This is one observation,
  not a nine-class or global compatibility finding.
- Initial `notebooks/Final_Project.ipynb` created with all imports in the first code
  cell and aggregate-only outputs by design. Actual dataset execution is pending.
- Docker regression report `docker/m2-tests.xml`: 54 passed in the completed full
  run. Repository-wide Ruff lint and format checks passed; later changes require
  their final check before commit. Synthetic tests measure infrastructure behavior,
  not source annotation quality, gesture accuracy or physical camera operation.

## Current scientific readiness

Raw inspected schema: a bounded official `val/like.json` record has `bboxes`,
`user_id`, `labels`, `united_bbox`, `united_label`, `hand_landmarks`, `meta`, and one
21×2 landmark array. This does not establish archive-wide schema validity.

Candidate classes (not yet accepted as a final measured taxonomy): `like`, `dislike`,
`fist`, `palm`, `peace`, `ok`, `one`, `call`, `rock`. Targets of 1,200/150/250 per
class in train/val/test are configuration budgets, not observed sample counts.

Actual full raw/processed counts, per-class counts, exclusions, split sizes and
subject/duplicate overlaps are **not yet available**. Training-inference aggregate
compatibility, final EDA figures, executed notebook outputs and training-ready
artifact integrity are **not yet established**. Physical webcam remains **NOT
VERIFIED**. **M4/M5 readiness: NO; separate approval is also required.**

Observed network limits: intermittent DNS errors, truncated range responses and
slow official object-storage transfers. Prefix/chunks remain private and resumable.
Sampled memory, not peaks: downloader ~30 MiB, compatibility worker ~86 MiB before
detector work, regression worker ~219 MiB at one sample. Inherited limit is 2 GiB,
2 CPUs per worker, numerical thread counts one. Unrelated containers were untouched.

## Resume checkpoint

First inspect `docker ps --filter name=route-gesture-worker-run` so an active
download is not started twice. Check `data/raw/hagrid-v2-1m/annotations.zip` and
`reports/metrics/m2-acquisition.json`. If acquisition is incomplete and no acquisition
worker is running, the exact next action is:

```powershell
docker compose -f compose.yaml -f compose.data.yaml run --rm worker python -m scripts.acquire_hagrid
```

Then run `scripts.prepare_data`, complete `scripts.check_hagrid_compatibility`,
inspect private overlays and aggregate errors, run `scripts.finalize_data` only
if the diagnostic passes, and execute `scripts.build_final_notebook`. Rerun
preparation to verify identical hashes/manifests; do not access test values for
selection. Finish Docker checks and audit every staged file before the authorized
commit/push/PR targeting the foundation branch. No model training or merge.

Commit SHA, new PR URL and exact hosted-CI outcome are pending preservation.
