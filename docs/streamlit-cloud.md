# M12 Streamlit Community Cloud preparation

Status: BLOCKED pending selection/provisioning of a private model source and account deployment. No public application URL has been verified.

## Preserved evidence

Prepared on feature/m12-streamlit-cloud from public main ff7b5c56d0ff6e12b57f6afbbad47057818c954d. Existing release/tag and frozen experiment artifacts are unchanged. No training, calibration, or final-test evaluation was performed.

Observed local classifier SHA-256: 4304fa74b6f7609b010c12b974a0df39c9aa87de80bdf58a527404534ae13a83.
Observed manifest SHA-256: 7565669792e88542fdfecb540f7f48fdcba0513db118876ba2de2c856075a413.

## Hosting and licensing review

Read all five pages of the locally preserved actual English HaGRID agreement (tmp/pdfs/hagrid-license.txt), alongside docs/third-party-licenses.md. Sections 2(a)(1) and 2(a)(4) grant reproduction/adaptation and format changes; 3(a) requires attribution, source/license links, disclaimer and modification notices; 3(b) requires compatible adapted-material licensing if applicable. The agreement does not expressly classify learned classifier parameters or prohibit server-side inference. Private storage does not waive these obligations. The inspected logistic classifier contains learned parameters rather than source image/feature rows, as recorded in the M5 review.

A conditional compliant path is private server-side storage with the actual same-version custom license and existing source/author/change/disclaimer notices retained, including notices for the hosting recipient where applicable. This is a clause-based engineering reading, not specific author permission or legal certainty. If that classification or hosting terms cannot be accepted, obtain written permission covering third-party server storage and public inference before upload. Do not upload raw data or training candidates. No model has been transferred during this preparation.

## Dependencies

requirements-cloud.txt is an exact hash-pinned production export from the unchanged uv.lock, excluding the dev group. It retains model-compatible scikit-learn 1.10.0, MediaPipe 1.4.0 and the single OpenCV contrib provider 5.1.0.95. It still includes plotting dependencies declared by the project; further removal requires an import/dependency audit.

IMPORTANT: Community Cloud prioritizes uv.lock over requirements.txt in an entrypoint directory. requirements-cloud.txt is a staging export, not an automatically selected deployment file. In a private deployment source, place its contents at requirements.txt and omit uv.lock/pyproject.toml from that deployment snapshot, retaining both unchanged in the development repository. Use Python 3.12. For the existing non-headless OpenCV wheel, validate Debian libgl1 and libglib2.0-0 requirements in the actual cloud build before claiming compatibility.

Official reference: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies

## Remaining implementation and manual gates

1. Select and authorize a private artifact source or private deployment repository. Do not commit the classifier into the public source repository.
2. Implement bounded, hash-verified atomic detector caching from the existing official m1-assets.json entry; download no dataset or fixture at startup. Preserve graceful initialization failure behavior.
3. Configure cloud STUN and optional authorized TURN using Streamlit secrets. Existing localhost empty ICE configuration must remain available. No TURN credentials have been provisioned.
4. In share.streamlit.io select the actual authorized deployment repository, deployment branch, app.py, Python 3.12, and requested subdomain gestureai-ibraheim. For the public source repository use Ibraheim11/real-time-hand-gesture-recognition, main, app.py only after a working private artifact loader exists.
5. Preserve accepted_artifact model/manifest verification before deserialization. No public artifact endpoint or Streamlit static directory may contain the model.
6. Verify all seven pages and real image inference, no hand, unknown and multiple hands. Preserve the 34% unknown false acceptance disclosure and distinguish benchmark accuracy from webcam performance.
7. Verify physical browser webcam permissions, incoming/processed counters, overlays, confidence, timing, stop/restart and audio-disabled/no-recording behavior on the deployed HTTPS app. Local historical webcam evidence is not cloud evidence.
8. Add README URL only after public unauthenticated HTTPS and actual inference checks pass.

Docker Ruff and pip check passed during preparation. Regression result is recorded separately when complete. Cloud image inference and webcam acceptance remain unverified. This document does not claim deployment completion.
`nObserved regression result: 77 passed in 62.96s in the accepted Docker worker.
