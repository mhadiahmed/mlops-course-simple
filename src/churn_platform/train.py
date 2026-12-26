"""Train the model. Completed on Day 10, extended Days 12-13.

Training means: the model learns weights from training data.
Run it from the project/ folder:
    PYTHONPATH=src python -m churn_platform.train
"""
from sklearn.linear_model import LogisticRegression

from churn_platform.data import load_data, split_data
from churn_platform.evaluate import evaluate_model
from churn_platform.features import build_pipeline


def build_model():
    """Return the full pipeline: preprocessor + logistic regression."""
    # TODO (Day 10): build it from features.build_pipeline.
    return build_pipeline(LogisticRegression(max_iter=1000))
    # raise NotImplementedError("Complete build_model on Day 10")


def train_model(X_train, y_train):
    """Load, validate, split, fit on training data, evaluate, save."""
    # TODO (Day 10): fit on training data only. Save with joblib.
    model = build_model()
    model.fit(X_train, y_train)
    return model
    # TODO (Day 12): log parameters and metrics to MLflow.
    # TODO (Day 13): register the model version. Do not auto-promote.
    # raise NotImplementedError("Complete train_model on Day 10")


def main():
    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test= split_data(df)
    print("Rows: ", len(df))
    print("Train rows: ", len(X_train))
    print("Validation rows: ", len(X_val))
    print("Test rows: ", len(X_test))
    model = train_model(X_train, y_train)
    metrics = evaluate_model(model, X_val, y_val)

    for name , value in metrics.items():
        print(f"Validation {name}: {value:.3f} ")


if __name__ == "__main__":
    main()
