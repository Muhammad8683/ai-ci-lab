# ai-ci-lab – Lab 07 solution

Everything in the lab (Parts 1-5) plus Graded Tasks 1-5 and Practice Q1-Q5 is implemented here.

## Run order (local)
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    flake8 app tests --max-line-length 100
    python -m pytest tests -v && python -m pytest tests -m core -v
    python ml/generate_history.py && python ml/train.py && python ml/flaky.py
    python -m perf.measure perf/baseline.json && python -m perf.measure perf/current.json
    python perf/perf_gate.py

## Where each task lives
| Item | Files |
| --- | --- |
| Task 1 | app/inventory.py, tests/test_inventory.py (7 tests, 3 marked core) |
| Task 2 | ml/generate_history.py, ml/train.py, ml/predict_risk.py, ml/metrics.md |
| Task 3 | .github/workflows/ci.yml (marker-based comment upsert, least-privilege permissions) |
| Task 4 | perf/measure.py, perf/perf_gate.py (env: P95_MAX_PCT, P99_MAX_PCT, MEM_MAX_PCT) |
| Task 5 | Jenkinsfile |
| Q1 / Q4 | practice/q1_develop.yml, practice/q4_checks_stage.groovy |
| Q2 | ml/train.py (ROC-AUC + top-3 forest importances) |
| Q3 | perf/measure.py (mean_ms) + perf/perf_gate.py (MEAN_MAX_PCT, default 20) |
| Q5 | ml/select_tests.py |

## Steps only you can do (need your GitHub / Jenkins)
1. `gh repo create ai-ci-lab --public --source=. --push`
2. Settings > Branches: require approval + checks `risk`, `test`, `perf`.
3. LOW PR:  `git switch -c feature/small-change`, append a comment to tests/test_orders.py, push, `gh pr create --fill`.
4. HIGH PR: the Step 4.5 commands (40 bulk files + 5 requirements lines).
5. Task 4 failing PR: add `_ = sum(i * i for i in range(200))` in the parse_orders loop.
   Task 4 passing PR: optimise parse_orders (e.g. avoid `strip()` and unpack directly), keeping behaviour identical.
6. Task 1 PR: add the inventory files on a branch, open a PR, approve, merge.
7. Jenkins: Part 5 commands; a failing build can be forced with a flake8 error.
