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
    return build_pipeline(LogisticRegression(max_iter=1000))


def train_model(X_train, y_train):
    """Load, validate, split, fit on training data, evaluate, save."""
    model = build_model()
    model.fit(X_train, y_train)
    return model


def main():
    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test= split_data(df)
    print(f"Rows: {len(df)}")
    print(f"Train rows: {len(X_train)}")
    print(f"Validation rows: {len(X_val)}")
    print(f"Test rows: {len(X_test)}")
    model = train_model(X_train, y_train)
    metrics = evaluate_model(model, X_val, y_val)

    for name , value in metrics.items():
        print(f"Validation {name}: {value:.3f}")


if __name__ == "__main__":
    main()
