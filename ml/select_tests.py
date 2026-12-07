"""Q5: print the pytest command for the tests matching the changed files."""
import os
import sys

FULL = "python -m pytest tests"


def select(changed):
    targets = []
    for path in changed:
        path = path.replace("\\", "/")
        if path.startswith("app/") and path.endswith(".py") and not path.endswith("__init__.py"):
            candidate = f"tests/test_{os.path.basename(path)}"
        elif path.startswith("tests/test_") and path.endswith(".py"):
            candidate = path
        else:
            return FULL  # unmapped change (config, deps, ...): run everything
        if not os.path.exists(candidate):
            return FULL
        if candidate not in targets:
            targets.append(candidate)
    return f"python -m pytest {' '.join(targets)}" if targets else FULL


if __name__ == "__main__":
    print(select(sys.argv[1:]))
