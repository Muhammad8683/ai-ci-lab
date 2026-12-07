import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]
MARKER = "<!-- ai-ci-risk-report -->"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def diff_features(base):
    files = lines = deps = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added != "-":  # binary files show "-"
            lines += int(added) + int(deleted)
            if path == "requirements.txt":
                deps += int(added)
    try:
        commits = len(git("log", "--since=30 days ago", "--author",
                          git("config", "user.email").strip(), "--oneline").splitlines())
    except subprocess.CalledProcessError:
        commits = 0
    return {
        "files_changed": files,
        "lines_changed": lines,
        "deps_updated": deps,
        # not derivable from git alone: CI may export the measured trend (% change)
        "test_duration_trend": float(os.environ.get("TEST_DURATION_TREND", 0)),
        "author_recent_commits": commits,
    }


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")
X = pd.DataFrame([feats])[FEATURES]

# 1: failure probability
model = joblib.load("ml/model.joblib")
prob = float(model.predict_proba(X)[0][1])

# 2: LOW / MEDIUM / HIGH
level = "LOW" if prob < 0.30 else "MEDIUM" if prob < 0.60 else "HIGH"

# 3: top 2 reasons (coef * value for logreg, importance * value for forests)
weights = model.coef_[0] if hasattr(model, "coef_") else model.feature_importances_
contrib = sorted(zip(FEATURES, weights * X.iloc[0].values), key=lambda t: -t[1])[:2]
reasons = [f"{name} = {feats[name]:g}" for name, _ in contrib]
print(f"Build risk: {level} ({prob:.2f})")
for r in reasons:
    print(f"  - {r}")

# 4: report files
with open("risk_comment.md", "w") as f:
    f.write(f"{MARKER}\n## Build risk: **{level}** ({prob:.2f})\n\n")
    f.write("| Signal | Value |\n| --- | --- |\n")
    for name in FEATURES:
        f.write(f"| {name} | {feats[name]:g} |\n")
    f.write("\nTop reasons: " + "; ".join(reasons) + "\n\n")
    f.write({"LOW": "Fast path: core tests only.",
             "MEDIUM": "Full test suite will run.",
             "HIGH": "Full test suite and extra review recommended."}[level] + "\n")
    f.write("\n_A score is a guide, not a guarantee; run the full suite before a release._\n")
with open("risk_level.txt", "w") as f:
    f.write(level)

# 5: expose to GitHub Actions
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"level={level}\n")
