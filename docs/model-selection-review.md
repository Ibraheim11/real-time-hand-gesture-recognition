# Model training and selection review

Educational review of the original recorded experiments; no new training or evaluation was performed.

## Pipeline
HaGRID annotations -> subject-isolated splits (10,800 training, 1,350 validation, 2,250 test) -> 52 wrist-relative features -> grouped three-fold training CV -> validation comparison -> training-only sigmoid calibration -> frozen selection and threshold -> one final held-out test evaluation.

## Recorded baseline validation comparison

| Family | Macro F1 |
| --- | ---: |
| Dummy | 0.022222 |
| Logistic Regression | 0.992609 |
| Random Forest | 0.992616 |
| SVM | 0.993353 |
| MLP | 0.990397 |

Source: [original comparison CSV](../reports/metrics/m4-model-comparison.csv), [calibrated finalists](../reports/metrics/m4-calibrated-finalists.json). Nine total experiments include bounded SVM and forest alternatives.

The predeclared near-tie rule permits finalists within 0.002 macro F1 of the best, favors avoiding stored support examples, and then favors smaller artifacts. Logistic Regression was selected. The SVM advantage was only about 0.000743 macro F1. Calibration used training-only grouped out-of-fold responses; validation determined selection and rejection policy. The test set was not a tuning resource.

## Recorded final results
Accuracy 99.11%, macro F1 0.991111, known coverage 95.20% at threshold 0.97, accepted accuracy 99.86%, unknown rejection 66% and false acceptance 34% on 400 source-domain negatives. These are not real-world webcam accuracy or hosted pretrained demo metrics.

## Defense preparation
Explain subject isolation, fold-fitted scaling, dummy baseline, macro F1, calibration, near-tie selection, and the difference between coverage and accepted accuracy. Explain why the frozen test ledger must remain untouched. Any future independent experiment needs separate authorization, permitted data and separate versioned outputs.

Original results and development attribution remain unchanged. This review is prepared with AI assistance; Mohamed's understanding and independent execution are not yet assessed.
