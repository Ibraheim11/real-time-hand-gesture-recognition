# GestureAI local application

Run in PowerShell from `D:\AI&MlL\real-time-hand-gesture-recognition`:

```powershell
docker compose -f compose.yaml -f compose.application.yaml up -d --no-build --wait app
docker compose -f compose.yaml -f compose.application.yaml ps
```

Open http://localhost:8501 in Windows Chrome or Edge. The overlay reuses the
accepted image while mounting the actual app/model/source and aggregate reports;
the app source and model artifacts are read-only. No full-repository/socket mount,
privileged access, new dependencies or global networking changes. Native Windows
Python is not used. A new clone needs the separately reviewed detector/model
payloads; the private classifier is never in Git or the build context.

The green trusted-model status requires both pinned M5 model and manifest hashes,
matching freeze/schema/order/sklearn version and threshold .97. Unavailable or
altered artifacts disable predictions; use Retry after restoring verified local
files. See model-training.md for local generation, not arbitrary uploaded Joblib.

## Recognition

Image Recognition: still JPEG/PNG/WebP, at most 10 MiB, 12 million decoded pixels
and 4096 pixels per side. EXIF display orientation is applied before both detector
and preview; no extra mirror or coordinate transformation. Transparent inputs are
converted to RGB; animated/corrupt/oversized images are rejected. Both original and
annotated images are transient. No upload is written to disk or cached.

Live Recognition: click Start and grant camera permission yourself. Audio is off.
The browser sends a target 640x480, ideal 15/max24 FPS; actual camera negotiation
can vary. Model input is unmirrored; the preview is also unmirrored. Each session
owns its detector and lock; stale frames are coalesced to the latest, no application
frame/history queue or recording. Counters and last prediction metadata are the
only retained per-session observations. Stats refresh once per second while playing
or manually. Processed FPS is server throughput, not camera/browser end-to-end time.
Detector resources close at track end and on navigation; Start creates a new processor.

States: recognized; unknown ("Unknown or low-confidence gesture."); no_hand;
multiple_hands; invalid_landmarks; invalid_input; model_unavailable. No-hand is
never a classifier class. Confidence is a calibrated closed-set score. Some unknown
poses pass the threshold incorrectly; measured held-out rejection/false acceptance
are 66%/34%. No temporal smoothing changes decisions.

## Physical webcam manual gate — developer-reported PASS

During this session the developer replied **"Camera works: all listed checks pass"**
to the checklist below. Record: `reports/evidence/docker/m7-manual-webcam.json`.
Agent browser automation could not initialize, so this is attributed to the
developer, not independent agent observation. Numeric live counters/FPS and ICE
candidate details were not collected. No personal media was saved.

1. Open Live Recognition and click Start; allow camera access.
2. Verify both Server-received frames and Processed frames increase.
3. Show supported gestures; check changing labels/confidence and the skeleton.
4. Remove your hand: verify no_hand and no label/confidence.
5. Show two hands: verify multiple_hands and no gesture label.
6. Stop: counters must stop; resources released becomes true. Restart and verify
   increasing counters and predictions again. Do not save personal camera images.

Report the actual observations; HTTP, a rendered preview or a synthetic video
test does not establish physical-media acceptance. Browser automation failed before
opening a surface in this session; neither screenshots nor live camera/FPS are claimed.

If counters remain zero: stop, inspect browser permission/console and
chrome://webrtc-internals or edge://webrtc-internals for ICE state/candidates, plus:

```powershell
docker compose -f compose.yaml -f compose.application.yaml logs --tail 80 app
```

No STUN/TURN service is configured by default. Browser/container bridge candidates
may not be mutually reachable. Do not disable firewall/security or expose global
ports. A separately reviewed authorized relay/network solution may be needed.
Never paste TURN credentials or personal camera media into reports.

## Acceptance commands

```powershell
docker compose -f compose.yaml -f compose.application.yaml run --rm worker python -m scripts.application_smoke
docker compose -f compose.yaml -f compose.application.yaml exec app python -m scripts.check_published_app
docker compose -f compose.yaml -f compose.application.yaml run --rm worker ruff check .
docker compose -f compose.yaml -f compose.application.yaml run --rm worker ruff format --check .
docker compose -f compose.yaml -f compose.application.yaml run --rm worker uv pip check
docker compose -f compose.yaml -f compose.application.yaml run --rm worker python -m pytest -q --junitxml=reports/evidence/docker/m6-m7-tests.xml
docker compose -f compose.yaml -f compose.application.yaml stop app
```

The last stop command is optional while the developer is testing. New evidence uses
separate filenames; accepted notebook, ledger, artifacts and earlier evidence are
preserved. There is no training, test evaluation, deployment or model publication
in this milestone. Overview/performance pages load only aggregate reports.
