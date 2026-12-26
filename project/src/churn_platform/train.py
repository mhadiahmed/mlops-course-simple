"""Train the model. Completed on Day 10, extended Days 12-13.

Training means: the model learns weights from training data.
Run it from the project/ folder:
    PYTHONPATH=src python -m churn_platform.train
"""


def build_model():
    """Return the full pipeline: preprocessor + logistic regression."""
    # TODO (Day 10): build it from features.build_pipeline.
    raise NotImplementedError("Complete build_model on Day 10")


def train_model():
    """Load, validate, split, fit on training data, evaluate, save."""
    # TODO (Day 10): fit on training data only. Save with joblib.
    # TODO (Day 12): log parameters and metrics to MLflow.
    # TODO (Day 13): register the model version. Do not auto-promote.
    raise NotImplementedError("Complete train_model on Day 10")


def main():
    train_model()


if __name__ == "__main__":
    main()
