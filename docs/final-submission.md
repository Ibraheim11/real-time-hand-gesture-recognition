# Current submission guide — December 16, 2026

GestureAI · Route Academy AI & Machine Learning Diploma · Project 3.7.

Project contributors: **Ibrahem Ashraf Shaldoum** (original academic development) and **Mohamed Hisham Qassim** (subsequent AI-assisted engineering). See [contributions](../CONTRIBUTIONS.md). Formal approval of the revised team remains unconfirmed.

## Submission evidence

- [Public repository](https://github.com/Ibraheim11/real-time-hand-gesture-recognition), [executed notebook](../notebooks/Final_Project.ipynb), [README](../README.md).
- [Online pretrained demonstration](https://gestureai-ibraheim.streamlit.app/): seven gestures at 0.50. The local academic model uses nine gestures at 0.97. No webcam or online accuracy claim.
- [Integration acceptance A1–A9](integration.md#academic-checklist) and [post-merge CI](https://github.com/Ibraheim11/real-time-hand-gesture-recognition/actions/runs/49682618969): 111 Python tests per Windows, Ubuntu and Docker; eight JavaScript tests per Windows and Ubuntu.
- The separate submission package includes an editable 18-slide presentation, static PDF, slide-by-slide roles and notes, live demonstration guide and editable technical report. Keep those materials with the team's approved submission archive.
- Proposed seven-minute presentation (3:30 each): Ibrahem slides 1, 2, 5–9, 12, 17; Mohamed slides 3, 4, 10, 11, 13–16, 18. Confirm the official duration.

## Before submitting

Confirm the official requirements and team approval. Rehearse the native PowerPoint playback and live demo on the actual presentation laptop; verify camera, mobile and hosted revision. Verify the authorized academic export locally without retraining or repeating the frozen test. Keep private data and weights out of public delivery. Use the static PDF and recorded image inference as fallback, not proof of live camera operation.

## Historical individual-delivery record

The following is retained for provenance and describes the earlier milestone, not the current team, test counts or deployment scope.


Developer: Ibrahem Ashraf Shaldoum. Route Academy AI & Machine Learning Diploma,
project 3.7. Individual-project approval is developer-provided information.

Submission repository: https://github.com/Ibraheim11/real-time-hand-gesture-recognition
Publication status and integration evidence: [final delivery](../reports/evidence/final-delivery.md).
No hosted recognition application is offered; the supported application runs locally.
The public source checkout does not contain trained weights or private dataset files.
The already provisioned developer workspace is required for the accepted trained
application; absent trusted artifacts produce an explicit unavailable-model state.

| Requirement | Evidence |
| --- | --- |
| A1 executed notebook, imports first | `notebooks/Final_Project.ipynb`; M8/M9 hash/execution audit |
| A2 dataset and EDA | 14,400 selected hands, nine classes; M2/M3 report and aggregate figures |
| A3 preprocessing and features | versioned 52-feature wrist-relative 2D implementation; geometry/parity tests |
| A4 comparisons, tuning, CV | nine saved experiments, baseline and logistic/forest/SVM/MLP comparisons; subject-grouped folds |
| A5 evaluation and export | frozen M5 report, one final evaluation, artifact manifest hashes; weights private |
| A6 live Streamlit | seven-page app; Docker HTTP/WebSocket acceptance; physical webcam PASS_DEVELOPER_REPORTED |
| A7 confidence and states | frozen .97 threshold; recognized/unknown/no_hand and malformed/multiple-hand states |
| A8 public GitHub and instructions | repository above; README, application and Docker guides; verification in final evidence |
| A9 individual contributions | CONTRIBUTIONS.md explicitly distinguishes developer and Codex assistance |

The saved final test macro F1 is 0.991111 on source landmarks, not live video.
Known coverage is .952 and accepted accuracy .998599. Held-out unknown rejection
is only .66 on the bounded source-domain negatives: .34 false acceptance. Show
this limitation clearly; scores are not proof that an input is a known gesture.
Dynamic gestures, multi-hand classification and cloud deployment are outside scope.

## Seven-minute presentation outline

1. Problem and demo (one minute): static single-hand image and live recognition;
   show known gesture, no hand and Stop/restart. Preview alone is insufficient.
2. Data (one minute): official subject splits, validation/quarantine, nine classes,
   14,400 selected hands, private data and dataset terms.
3. Features (one minute): MediaPipe pretrained landmarks plus custom classifier;
   21 x 2 coordinates, wrist translation, max-radius normalization and distances,
   52 dimensions; same implementation in training/inference. Orientation retained.
4. Experiments (one minute): dummy baseline and comparisons, grouped CV,
   training-only preprocessing, validation selection/calibration/rejection.
5. Evaluation (one minute): frozen model before one final test, confusion matrix,
   macro F1/coverage, unknown rejection limitation, no repeated final evaluation.
6. Engineering (one minute): non-root CPU Docker, bounded uploads, distinct states,
   77 tests, unchanged hashes; 30.91 ms median/39.25 ms p95 offline CPU processing,
   54,962-byte classifier. Do not describe this as measured webcam FPS.
7. Delivery and limitations (one minute): public source/evidence, private weights,
   reproducibility boundaries, no hosted demo, developer-reported camera gate.

Rehearsal prompts: explain subject leakage, why random internal calibration was
avoided, why threshold uses validation, why no_gesture differs from no_hand, why
orientation is retained, and why high landmark-test accuracy does not imply live
open-set reliability. Rehearsal and academy submission remain developer actions;
neither is claimed to have occurred.
