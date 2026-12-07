# Failure model metrics

Held-out test set (25%, stratified, random_state=42). Threshold 0.5.

| Model | Features | Precision | Recall | False alarm rate | ROC-AUC |
| --- | --- | --- | --- | --- | --- |
| Logistic regression | before (3) | 0.685 | 0.597 | 0.193 | 0.728 |
| Random forest | before (3) | 0.564 | 0.500 | 0.273 | 0.660 |
| Logistic regression | after (5) | 0.655 | 0.613 | 0.227 | 0.731 |
| Random forest | after (5) | 0.610 | 0.581 | 0.261 | 0.703 |

Top 3 random forest feature importances (5 features): test_duration_trend (0.262), lines_changed (0.246), files_changed (0.210)

**Choice:** I switched the saved model to Logistic regression because it has the higher F1 (0.633) on the held-out test set.
