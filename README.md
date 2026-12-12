# Real-Time AI Hand Gesture Recognition System

Route Academy AI & Machine Learning Diploma project **3.7**, developed individually by **Ibrahem Ashraf Shaldoum**.

The planned system uses pretrained MediaPipe hand detection and a custom-trained static gesture classifier. Mandatory inputs are uploaded images and live browser webcam video, with landmark overlays, labels, confidence, low-confidence rejection, and a separate no-hand state.

**Status: M0 discovery completed with WARN on December 12, 2026 (Africa/Cairo).** This repository currently contains documentation only. No environment, trained model, executed notebook, application, or deployment exists. Local execution instructions will be added and tested during M1–M9; there is no runnable command yet. Public GitHub delivery is planned for `Ibraheim11/real-time-hand-gesture-recognition`; no remote was created in M0.

## Dataset and proposed approach

HaGRIDv2-1M is the preferred candidate, using a bounded subset of its existing 2D landmarks. Its [official repository](https://github.com/hukenovs/hagrid) provides the annotation source. No full dataset was downloaded. Taxonomy, sample count, coordinate compatibility, and permitted redistribution remain conditional; see [dataset discovery](docs/dataset-discovery.md).

Proposed stack: installed Python 3.12, MediaPipe Tasks, NumPy, Pandas, scikit-learn, one OpenCV distribution, Matplotlib, Seaborn, Joblib, Jupyter, Streamlit, streamlit-webrtc, and Pytest. Versions are unpinned pending M1 resolution and smoke tests.

## Project documentation

- [Requirements](docs/requirements.md) and [acceptance criteria](docs/acceptance-criteria.md)
- [Architecture](docs/architecture.md), [modeling](docs/modeling-strategy.md), and [evaluation](docs/evaluation-strategy.md)
- [Roadmap](docs/roadmap.md), [risks](docs/risks-and-mitigations.md), and [decisions](docs/decision-log.md)
- [Discovery evidence and environment inventory](reports/evidence/m0-discovery.md)
- [Individual contributions](CONTRIBUTIONS.md)

Target completion: December 13, 2026. Submission: before December 16, 2026. Cloud deployment is optional; deployment link: unavailable.
