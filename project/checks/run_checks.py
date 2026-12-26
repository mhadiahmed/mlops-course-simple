"""Friendly self-checks for the MLOps course.

Usage (from the project/ folder):
    python checks/run_checks.py --week 1

PASS = good. FAIL = read the message. It tells you what to fix
and which lesson to re-read. Failing early is normal:
checks for lessons you did not do yet will fail.
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
ROOT = os.path.join(os.path.dirname(__file__), "..")
RESULTS = []


def check(name, fn, lesson):
    try:
        fn()
        RESULTS.append((True, name, ""))
    except Exception as exc:
        RESULTS.append((False, name, f"{exc}  -> re-read {lesson}"))


def assert_true(condition, message):
    if not condition:
        raise AssertionError(message)


def file_exists(relative_path):
    return os.path.exists(os.path.join(ROOT, relative_path))


def week1():
    import pandas as pd

    df = pd.read_csv(os.path.join(ROOT, "data", "churn.csv"))
    check("data has 5000 rows",
          lambda: assert_true(len(df) == 5000, f"got {len(df)} rows"),
          "Day 0 part 1")
    check("churn rate is near 25%",
          lambda: assert_true(0.23 < df["churned"].mean() < 0.27,
                              "unexpected churn rate"),
          "Day 0 part 2")
    check("no missing values in data",
          lambda: assert_true(int(df.isna().sum().sum()) == 0,
                              "found missing values"),
          "Day 0 part 3")
    exercises = os.path.join(ROOT, "exercises")
    count = len([f for f in os.listdir(exercises) if f.endswith(".py")]) \
        if os.path.isdir(exercises) else 0
    check("you wrote exercise files (at least 4 .py files)",
          lambda: assert_true(count >= 4, f"found {count} exercise files"),
          "Week 1 lessons")
    notes = os.path.join(ROOT, "notes")
    note_count = len([f for f in os.listdir(notes) if f.endswith(".md")]) \
        if os.path.isdir(notes) else 0
    check("you wrote notes (at least 1 .md file)",
          lambda: assert_true(note_count >= 1, "no notes found"),
          "Day 1")


def week2():
    def preprocessor_works():
        from churn_platform.features import build_preprocessor
        result = build_preprocessor()
        assert_true(result is not None, "build_preprocessor returned None")

    check("build_preprocessor is implemented", preprocessor_works, "Day 10")
    def good_data_accepted():
        from churn_platform.data import load_data, validate_data
        assert_true(validate_data(load_data()) is True,
                    "good data was not accepted")

    def bad_label_rejected():
        from churn_platform.data import load_data, validate_data
        df = load_data()
        df.loc[0, "churned"] = 7
        try:
            validate_data(df)
        except ValueError:
            return
        raise AssertionError("bad label 7 was not rejected")

    def bad_contract_rejected():
        from churn_platform.data import load_data, validate_data
        df = load_data()
        df.loc[0, "contract_type"] = "forever"
        try:
            validate_data(df)
        except ValueError:
            return
        raise AssertionError("unknown contract_type was not rejected")

    check("validate_data accepts good data", good_data_accepted, "Day 11")
    check("validate_data rejects bad label", bad_label_rejected, "Day 11")
    check("validate_data rejects unknown contract",
          bad_contract_rejected, "Day 11")
    tests = os.path.join(ROOT, "tests")
    test_count = len([f for f in os.listdir(tests)
                      if f.startswith("test_") and f.endswith(".py")]) \
        if os.path.isdir(tests) else 0
    check("you wrote test files", lambda: assert_true(
        test_count >= 1, "no test files found"), "Day 14")


def week3():
    check("Dockerfile exists",
          lambda: assert_true(file_exists("Dockerfile"), "missing Dockerfile"),
          "Day 16")
    check("GitHub Actions workflow exists",
          lambda: assert_true(file_exists(".github/workflows/ci.yml"),
                              "missing .github/workflows/ci.yml"),
          "Day 17")

    def api_imports():
        import churn_platform.api  # noqa: F401

    check("api module imports without error", api_imports, "Day 15")
    notes = os.path.join(ROOT, "notes")
    note_count = len([f for f in os.listdir(notes) if f.endswith(".md")]) \
        if os.path.isdir(notes) else 0
    check("you wrote Week 3 notes (rollback / latency)",
          lambda: assert_true(note_count >= 3,
                              f"found {note_count} note files"),
          "Days 18 and 21")


def week4():
    def psi_same_is_small():
        import numpy as np
        from churn_platform.drift import population_stability_index
        rng = np.random.default_rng(0)
        values = rng.normal(0, 1, 2000)
        psi = population_stability_index(values, values.copy())
        assert_true(psi < 0.05, f"PSI for same data should be small, got {psi:.3f}")

    def psi_shifted_is_large():
        import numpy as np
        from churn_platform.drift import population_stability_index
        rng = np.random.default_rng(0)
        values = rng.normal(0, 1, 2000)
        psi = population_stability_index(values, values + 2)
        assert_true(psi > 0.2, f"PSI for shifted data should be large, got {psi:.3f}")

    check("PSI same distribution is small", psi_same_is_small, "Day 26")
    check("PSI shifted distribution is large", psi_shifted_is_large, "Day 26")
    notes = os.path.join(ROOT, "notes")
    note_count = len([f for f in os.listdir(notes) if f.endswith(".md")]) \
        if os.path.isdir(notes) else 0
    check("you wrote Week 4 notes (cloud / retraining / audit)",
          lambda: assert_true(note_count >= 5,
                              f"found {note_count} note files"),
          "Days 24, 27, 28")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--week", type=int, required=True, choices=[1, 2, 3, 4])
    args = parser.parse_args()
    {1: week1, 2: week2, 3: week3, 4: week4}[args.week]()
    failed = 0
    for ok, name, message in RESULTS:
        print(("PASS" if ok else "FAIL"), "-", name,
              "" if ok else f"({message})")
        failed += 0 if ok else 1
    print(f"\n{len(RESULTS) - failed}/{len(RESULTS)} checks passed.")
    if failed:
        print("Fix the FAIL lines, then run this again.")
        print("Stuck for more than 1 hour? Read the lesson Hint,")
        print("then solutions/answers.md for that lesson only.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
