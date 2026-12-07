import json
import os
import sys

# (metric, env var, default max % worse). mean_ms is the Q3 extension.
CHECKS = [
    ("p95_ms", "P95_MAX_PCT", 10.0),
    ("p99_ms", "P99_MAX_PCT", 20.0),
    ("peak_kb", "MEM_MAX_PCT", 15.0),
    ("mean_ms", "MEAN_MAX_PCT", 20.0),
]

# 1: read results
with open("perf/baseline.json") as f:
    base = json.load(f)
with open("perf/current.json") as f:
    cur = json.load(f)

# 2: compare
failed = False
for metric, env, default in CHECKS:
    limit = float(os.environ.get(env, default))
    change = (cur[metric] - base[metric]) / base[metric] * 100
    status = "FAIL" if change > limit else "ok"
    print(f"{metric:8s} baseline={base[metric]:10.3f} current={cur[metric]:10.3f} "
          f"change={change:+6.1f}% (limit {limit:g}%) {status}")
    failed = failed or change > limit

if failed:
    print("Performance regression detected")
    sys.exit(1)
# 3: pass
print("Performance OK")
