# GestureAI defense study guide

This is preparation material, not evidence of student mastery or new experiments.

## Explain the pipeline in order
1. Static single-hand recognition problem and nine academic classes.
2. HaGRID annotations, subject-disjoint train/validation/test splits and limitations.
3. MediaPipe 21 XY landmarks: subtract wrist, divide by maximum wrist radius, concatenate 42 coordinates and 10 fingertip distances. No z, rotation normalization or aspect correction.
4. Training-only grouped cross-validation and fold-fitted scaling; compare dummy, logistic, SVM, forest and MLP.
5. Training-only out-of-fold sigmoid calibration, validation near-tie rule, frozen Logistic Regression and threshold 0.97.
6. Held-out source-landmark accuracy 99.11%, macro F1 0.991111; coverage 95.20%, accepted accuracy 99.86%. Unknown rejection 66%; 34% false acceptance on the selected source-domain negative sample.
7. Local inference and Streamlit presentation, distinct from separate hosted pretrained demonstration. Never claim academic accuracy for live webcam or cloud demo.
8. Explain actual subsequent changes only after testing; identify original development and AI assistance.

## Review questions
- Why must subjects be separated, not just rows?
- Why fit scaling inside each fold?
- Why use a dummy baseline and macro F1?
- Why select logistic instead of the slightly higher validation SVM?
- Why is closed-set confidence not proof of a supported gesture?
- How do no-hand, multiple-hands, unknown and internal errors differ?
- Why can the academic and hosted label mappings not be swapped?
- What does a successful physical camera test establish that CI does not?
- Which changes did each teammate actually perform, and how are they evidenced?

## Evidence to consult
[Model selection review](model-selection-review.md), [model card](model-card.md), [architecture](architecture.md), [application guide](application-guide.md), [contribution record](../CONTRIBUTIONS.md).

Study from the course: Python 1–4, NumPy 5, Pandas 6, visualization 7, preprocessing 8–9, logistic 11, SVM 12, evaluation 13, forest 14, Streamlit 18, ANN 19, MediaPipe 21. Session titles only were inspected. Additional project-specific concepts need instruction and independent assessment.
