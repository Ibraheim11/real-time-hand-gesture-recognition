# Requirements baseline

Status labels used throughout: **Verified** = directly observed; **Upstream** = authoritative publisher claim; **Proposed** = recommendation awaiting validation or approval; **Assumption** = untested premise; **Mandatory** = user requirement; **Optional** = bonus only. Research date: December 12, 2026, Africa/Cairo.

## Mandatory academic deliverables

| ID | Requirement | Acceptance evidence |
| --- | --- | --- |
| A1 | Fully executed Jupyter notebook; every import in first code cell | Clean top-to-bottom execution, saved outputs, import audit |
| A2 | Dataset loading and documentation, EDA and visualizations | Provenance, schema, measured counts, class/subject distributions and missingness |
| A3 | Preprocessing and feature engineering | Shared versioned implementation and parity tests |
| A4 | Dummy baseline, at least two meaningful trained comparisons, hyperparameter tuning and appropriate cross-validation | Reproducible experiment table and grouped folds |
| A5 | Final training and evaluation; exported model and preprocessing pipeline | Untouched test report, artifact manifest and reload test |
| A6 | Working Streamlit application with live webcam | Actual Windows/browser manual acceptance record |
| A7 | Prediction labels and confidence where feasible | Model score provenance and rejection behavior |
| A8 | Public GitHub repository, README with description/data/local execution/deployment link if available | Public URL and independently repeated run instructions |
| A9 | Individual contributions | Updated CONTRIBUTIONS.md |

## Mandatory functional requirements

Static single-hand classification; uploaded image and real-time browser webcam; landmark overlay; confidence; low-confidence rejection; no-hand detection; responsive and clear interface; model comparison and evaluation. Recognized, unknown/low confidence, and no hand are separate states. Invalid inputs produce clear errors; multiple hands require an explicit single-hand prompt rather than silent selection. No persistent webcam recording by default.

## Constraints and optional scope

Seed 42; CPU-friendly training; subject separation; no test-driven tuning; no fabricated evidence; no raw datasets, secrets or private media in Git; honor licenses. Dynamic recognition is outside mandatory scope. Optional: video uploads, performance UI, history, analytics, result export, cloud deployment, Docker, XGBoost and Plotly. Internal latency measurement remains mandatory evaluation even if a live FPS display is omitted.

M0 only: inspect and document. No environment creation, full stack installation, full image downloads, training, application implementation, remote creation or publication. M1 requires explicit approval. Project metadata and deadlines are user supplied; see README.

M1 update: explicit approval was granted for repository/environment foundation, private GitHub baseline and M1 PR, resolved dependency installation, licensed smoke assets, synthetic infrastructure checks and a clearly labeled camera-preview smoke app. M0 evidence is preserved. No full dataset, final preprocessing, project training/tuning, final UI, cloud deployment, PR merge, public visibility change or M2 work is authorized by that approval.
