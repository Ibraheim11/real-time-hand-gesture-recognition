# GestureAI integration · December 16, 2026

## Scope and operation

The public main combines the three contributor branches; integration PR #8 was merged on December 16, 2026. The private cloud integration PR #1 was also merged. Follow the [README](../README.md) for setup. See [architecture](architecture.md) for execution paths and [attribution](../CONTRIBUTIONS.md) for responsibilities.

| Path | Input and processing | Classes and policy |
| --- | --- | --- |
| Academic app.py | Upload or local WebRTC → CPU Hand Landmarker → 52 features → calibrated Logistic Regression | like, dislike, fist, palm, peace, ok, one, call, rock. Fixed threshold 0.97 |
| Pretrained demo.py | In-browser camera with Tasks Vision 0.10.21 or server-side still image and snapshot | Closed_Fist, Open_Palm, Pointing_Up, Thumb_Down, Thumb_Up, Victory, ILoveYou. Fixed threshold 0.50 |

One static hand is supported. No hand, multiple hands, unknown and malformed inputs are distinct. The browser detector and classifier run together in the pretrained recognition task. The academic path distinguishes detector, geometry, classifier and overlay errors. An unavailable academic artifact disables classification. Install only the trusted export and use Retry. Neither path records media. A still upload or snapshot is sent to the server and may remain in the current widget until cleared.

## Practice and analytics

Select a target on Live Recognition. An attempt begins on the first matching frame. Hold for one second. A wrong, unknown or missing hand interrupts the run. A gap over 500 ms restarts an unfinished attempt. A completed hold stays latched until release or reset. Reset or changing target starts a clean count. Practice never changes inference.

Processed FPS is measured between processed frames. Rejections count unknown, multiple hands or invalid landmarks, excluding no-hand frames. Frequencies count recognized frames. Stability is the fraction of up to 12 recent predictions agreeing with the current recognized label. History retains at most 10 gesture transitions. No image enters these counters. Academic Stop ends processing and clears the active result while leaving the session summary. Restart creates a new processor. Browser Stop or tab hiding clears the canvas, score and session. Switching to Snapshot removes the live component.

## Verification

From the repository root with the locked environment and both preparation commands completed, run

```powershell
uv lock --check
uv pip check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
node --test tests/browser.test.mjs tests/practice.test.mjs
```

Windows Python 3.12.10 and Node 22.22.3 were used. The initial pytest run had 107 passes and four failures. AppTest needed absolute paths and the detector fixture needed in-memory decoding on a Unicode Windows path. A native handle exception accompanied the demo initialization failure. With Python-level capture the four affected tests passed and the full suite passed 111 tests in 90.53 seconds. The equivalent pytest default was then configured and four real detector/demo tests passed again. Ruff lint and formatting passed for 125 files, 144 installed packages passed dependency checks and all eight Node tests passed. The detector probe saw one hand with 21 landmarks.

Server-side inference recognized the licensed thumb fixture and returned no hand for a blank image. Both still-image input routes were tested with mocks. The standalone browser component recognized the official thumb example, cleared the prediction on Stop and displayed the Victory instructions. Simulated tests cover camera cancellation, permission denial and cleanup. No physical camera or production console was verified in that local run. Subsequent hosted CI evidence is recorded below.

The recorded notebook blob has SHA-256 `27a05f42e8febd9a56c2fbc8769949be83d66da64c9b9a8e55f5f66329709ad2`. The public ledger is complete, has one run and matches the evaluation JSON hash. No training, test prediction, recalibration or notebook execution took place on the academic run. A new exclusive first-access reservation was tested only against temporary synthetic files.

## Academic checklist

See [requirements](requirements.md), [historical submission evidence](final-submission.md) and [model card](model-card.md).

| Item | Status | Evidence and boundary |
| --- | --- | --- |
| A1 notebook | Verified | Saved cells numbered 1–12, zero saved errors, AST imports only in cell one, hash preserved |
| A2 data and EDA | Verified from records | M2/M3 data report, saved EDA and 14,400 selected hands. Private rows unavailable |
| A3 preprocessing | Verified | Shared versioned geometry and regression tests. Real HaGRID parity is historical evidence |
| A4 comparisons and tuning | Verified from records | Nine saved comparisons, dummy baseline and grouped folds. No fresh fitting |
| A5 evaluation and export | Verified records / blocked reload | Preserved freeze and ledger. Private trained export unavailable for a fresh reload |
| A6 live application | Developer-reported / not tested on hardware | Historical M7 camera checklist. Current script, component and simulated lifecycle checks passed |
| A7 labels and scores | Verified in tests | Synthetic academic states and real pretrained fixture. Academic camera confidence untested |
| A8 public delivery | Verified baseline | Public source, setup instructions and separate demo link. Deployed revision unverified |
| A9 attribution | Verified record / pending decision | Contribution history preserved. Academy approval for revised team unconfirmed |
| Practice, analytics and browser demo | Optional | Engineering additions outside the frozen benchmark |

Academic accuracy of 99.11% is for held-out source landmarks. Known coverage was 95.20%. Unknown rejection was 66% on the documented negative sample. Neither browser nor webcam accuracy was measured.

## Deployment and manual acceptance

Keep the deployment repository private. Review shared source first. Preserve its existing app.py, Python 3.12, pinned requirements, native packages, notices, model bundles and example. Confirm the two pretrained model files match SHA-256 `97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482`. Use HTTPS with camera permission, WebAssembly and access to jsDelivr for the pinned runtime. No TURN or paid API is needed. Never provision academic weights for this demonstration.

**MANUAL VERIFICATION REQUIRED** before approving a release

- Confirm the intended deployment repository, revision and entry point in the hosting console. Coordinate a production merge separately if auto-deployment is enabled.
- Verify desktop and mobile layouts, keyboard access, permission denial, unplug, cancel during startup, hide tab, navigate away, Stop and restart.
- Check mirrored alignment, changing gestures, blank and two-hand scenes, frame counters, partial holds, release, reset and stale preview removal.
- Test actual camera snapshots and uploads. On an authorized academic machine verify trusted startup and live inference without accessing the final test set.
- Confirm the hosted model disclosure, privacy text and absence of audio, video recording or live demo frame uploads.

## Post-merge acceptance evidence (December 16, 2026)

[Public main CI run 49682618969](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/actions/runs/49682618969) completed successfully at `36f88a07d1fb6c14ca536d597f97792944624811`. Job logs confirm 111 Python tests each on Windows, Ubuntu and Docker, eight Node tests each on Windows and Ubuntu, and passing Ruff checks. The private deployment integration is merged; the shared demo UI at revision `273a74af3c61c8ed6bdaeb1f8b3935dde701a23f` matches the tested public revision. These checks do not establish the live hosted revision or physical-camera acceptance. Documentation-only cleanup does not change the frozen evaluation or runtime.
