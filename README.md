# GestureAI

**Real-Time Intelligent Hand Gesture Recognition**  
Route Academy · AI & Machine Learning Diploma · Project 3.7

| Project contributors | Contribution |
| --- | --- |
| Ibrahem Ashraf Shaldoum | Original academic development |
| Mohamed Hisham Qassim | Subsequent AI-assisted engineering |

See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for individual attribution and the distinction between contribution and formal academy approval.

**[Open the online demo](https://gestureai-ibraheim.streamlit.app/)** · **[Academic notebook](notebooks/Final_Project.ipynb)** · **[Submission guide](docs/final-submission.md)**

## What GestureAI does

Recognizes supported static single-hand poses from camera frames or still images, displays landmarks and confidence, and distinguishes no hand, multiple hands and low-confidence outputs. The pretrained demo includes guided practice, a one-second hold rule, session counters, recent gesture history and stability. Live demo frames stay in the browser; uploads and snapshots are processed on the server. Neither path records video.

## Two separate recognition systems

| | Academic application | Online demonstration |
| --- | --- | --- |
| Entry point | `app.py` | `demo.py` (public local demo) |
| Model | Calibrated Logistic Regression | Pretrained MediaPipe Gesture Recognizer |
| Input representation | 21 landmarks, 52 engineered features | Pretrained recognition task |
| Supported classes | 9 | 7 |
| Acceptance threshold | 0.97 | 0.50 |
| Live inference | Local Python / WebRTC | Browser JavaScript / WASM |
| Academic test metrics | See below | Not measured using the academic protocol |

Academic labels: call, dislike, fist, like, ok, one, palm, peace, rock. Demo labels: Closed_Fist, Open_Palm, Pointing_Up, Thumb_Down, Thumb_Up, Victory, ILoveYou.

## Recorded academic evaluation

HaGRIDv2-1M annotations; balanced selection of 14,400 hands; 10,800 training, 1,350 validation, 2,250 test. Subject-separated partitions, grouped cross-validation and training-only calibration. Model and rejection threshold were frozen before final testing.

| Metric | Recorded result |
| --- | ---: |
| Closed-set accuracy (2,230 / 2,250) | 99.11% |
| Macro F1 | 0.991111 |
| Known coverage | 95.20% |
| Accepted known accuracy | 99.86% |
| Unknown rejection (264 / 400) | 66.00% |

These are stored-landmark results, **not webcam or online demo accuracy**. The negative sample had 34% false acceptance. No fresh academic evaluation or retraining was performed during subsequent integration. See [model card](docs/model-card.md), [training](docs/model-training.md) and [frozen evaluation](reports/metrics/m5-test-evaluation.json).

## Run locally

Use Python 3.12.10 and uv. Run from the repository root.

```powershell
uv sync --locked --group dev
uv run --locked python -m scripts.fetch_smoke_assets
uv run --locked python -m scripts.prepare_demo
uv run --locked streamlit run demo.py --server.address 127.0.0.1
```

The preparation commands verify public smoke assets and the official pretrained bundle. For the academic application, use `uv run --locked streamlit run app.py --server.address 127.0.0.1` with an authorized accepted export under `model/artifacts/m4-m5/export`. Private academic weights and dataset rows are not included. Do not retrain or access the final test set to start the app.

## Verification

[GitHub Actions run 49682618969](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/actions/runs/49682618969) passed at source revision `36f88a07d1fb6c14ca536d597f97792944624811`: 111 Python tests on Windows, Ubuntu and Docker; 8 Node tests on Windows and Ubuntu; lint and formatting passed. This evidence precedes documentation-only cleanup.

```powershell
uv run --locked pytest -q
node --test tests/browser.test.mjs tests/practice.test.mjs
```

Prepare the verified assets first. Physical-camera, mobile and authorized academic-artifact reload acceptance for the updated version still require manual verification. The hosted revision is not independently confirmed by these tests.

## Documentation

- [Architecture](docs/architecture.md), [feature engineering](docs/feature-engineering.md), [dataset validation](docs/dataset-validation.md)
- [Integration and operation](docs/integration.md), [application guide](docs/application-guide.md), [cloud deployment](docs/streamlit-cloud.md)
- [Requirements A1–A9](docs/requirements.md), [submission guide](docs/final-submission.md), [defense study guide](docs/defense-study-guide.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md), [license review](docs/third-party-licenses.md)

The original milestone narrative remains in the [previous README revision](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/blob/36f88a07d1fb6c14ca536d597f97792944624811/README.md), [historical delivery evidence](reports/evidence/final-delivery.md) and [v1.0.0](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/releases/tag/v1.0.0). Preserve academic results, history, private artifacts and licensing boundaries.
