import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    # Task 2 features: % change in test duration vs. previous build, and how many
    # commits the author made in the last 30 days (rushed work fails more often)
    "test_duration_trend": rng.normal(0, 10, n).round(2),
    "author_recent_commits": rng.integers(0, 30, n),
})

# 1: failure score that grows with every feature (intercept re-centred for ~40% failures)
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.05 * df["test_duration_trend"]
    + 0.03 * df["author_recent_commits"]
    - 3.65
    + rng.normal(0, 0.3, n)
)
# 2: score -> probability -> sampled 0/1 outcome
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)

# 3: 5 tests x 20 runs; three tests flip often, one is borderline, one is stable
fail_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.05,
    "test_inventory_remove": 0.30,
    "test_perf_smoke": 0.45,
    "test_network_mock": 0.35,
}
rows = []
for test, p in fail_chance.items():
    for run in range(1, 21):
        rows.append((test, run, "fail" if rng.random() < p else "pass"))
pd.DataFrame(rows, columns=["test", "run", "result"]).to_csv("ml/test_runs.csv", index=False)
print(f"failure rate: {df['failed'].mean():.1%}  ({n} builds)")
