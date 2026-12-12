# Engineering instructions

Project: Route Academy AI & Machine Learning Diploma, project 3.7. Developer: Ibrahem Ashraf Shaldoum. Individual project approved by academy (user-provided information).

- Current milestone: M0 completed with WARN. Do not begin M1 without explicit user approval.
- Preserve completed work. Inspect actual files and Git status before edits; never perform destructive cleanup.
- Windows / PowerShell workspace: `D:\AI&MlL\real-time-hand-gesture-recognition`.
- Mandatory scope: static, single-hand gestures; image upload and live browser webcam; custom-trained classifier on pretrained landmark detection. Dynamic gestures are excluded.
- Never invent data counts, metrics, test outcomes, license permissions, or webcam verification. Distinguish observed evidence, upstream claims, assumptions, and proposed decisions.
- Seed 42. Preserve official subject splits; assert subject and sample separation. Fit preprocessing and tune models without test access.
- Training and inference must call the same versioned feature implementation. Initial proposal is 21 x 2 image-normalized points; do not silently add depth or handedness.
- All notebook imports belong in the first code cell. Final notebook must execute top to bottom with saved outputs.
- Use modular Python and meaningful automated tests for feature geometry, validation, split integrity, artifact round trips, and inference states. No full stack installation or training during M0.
- Never commit credentials, environments, raw datasets, personal webcam media, or unreviewed model assets. Dataset licenses and code licenses are separate.
- Unknown/low confidence and no-hand are distinct states. `no_gesture` denotes hands and must not mean no hand.
- Optional features must not delay mandatory delivery. Target December 13, 2026; submit before December 16, 2026 (Africa/Cairo).
- See [decision log](docs/decision-log.md), [acceptance criteria](docs/acceptance-criteria.md), and [M0 evidence](reports/evidence/m0-discovery.md).
