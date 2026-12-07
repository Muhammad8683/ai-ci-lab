import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

BASE_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = BASE_FEATURES + ["test_duration_trend", "author_recent_commits"]
df = pd.read_csv("ml/build_history.csv")
y = df["failed"]


def make_models():
    return {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }


def evaluate(features):
    """Train both models on `features`; return (results dict, fitted models)."""
    X_train, X_test, y_train, y_test = train_test_split(
        df[features], y, test_size=0.25, stratify=y, random_state=42
    )
    results, fitted = {}, {}
    for name, model in make_models().items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        results[name] = {
            "precision": precision_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "false_alarm": fp / (fp + tn),
            "f1": f1_score(y_test, pred),
            "auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
        }
        fitted[name] = model
    return results, fitted


before, _ = evaluate(BASE_FEATURES)
after, models = evaluate(FEATURES)

for label, res in (("BEFORE (3 features)", before), ("AFTER (5 features)", after)):
    print(f"\n{label}")
    for name, m in res.items():
        print(f"  {name:7s} precision={m['precision']:.3f} recall={m['recall']:.3f} "
              f"false_alarm={m['false_alarm']:.3f} roc_auc={m['auc']:.3f}")

# Q2: three largest random forest feature importances
forest = models["forest"]
top3 = sorted(zip(FEATURES, forest.feature_importances_), key=lambda t: -t[1])[:3]
print("\nTop 3 forest feature importances:")
for feat, imp in top3:
    print(f"  {feat:22s} {imp:.3f}")

# Task 2: keep whichever model has the higher F1 after the new features
best = max(after, key=lambda k: after[k]["f1"])
joblib.dump(models[best], "ml/model.joblib")
names = {"logreg": "Logistic regression", "forest": "Random forest"}
verdict = (f"I switched the saved model to {names[best]} because it has the higher F1 "
           f"({after[best]['f1']:.3f}) on the held-out test set.")
print("\n" + verdict)

with open("ml/metrics.md", "w") as f:
    f.write("# Failure model metrics\n\n")
    f.write("Held-out test set (25%, stratified, random_state=42). Threshold 0.5.\n\n")
    f.write("| Model | Features | Precision | Recall | False alarm rate | ROC-AUC |\n")
    f.write("| --- | --- | --- | --- | --- | --- |\n")
    for label, res in (("before (3)", before), ("after (5)", after)):
        for name in ("logreg", "forest"):
            m = res[name]
            f.write(f"| {names[name]} | {label} | {m['precision']:.3f} | {m['recall']:.3f} "
                    f"| {m['false_alarm']:.3f} | {m['auc']:.3f} |\n")
    f.write("\nTop 3 random forest feature importances (5 features): "
            + ", ".join(f"{a} ({b:.3f})" for a, b in top3) + "\n")
    f.write(f"\n**Choice:** {verdict}\n")
