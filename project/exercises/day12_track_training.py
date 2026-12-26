from pathlib import Path

import mlflow
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from churn_platform.config import RANDOM_STATE
from churn_platform.data import load_data, split_data
from churn_platform.evaluate import evaluate_model
from churn_platform.features import build_preprocessor
from churn_platform.train import train_model


def track_run(model, model_type, X_val, y_val, train_rows):
    metrics = evaluate_model(model, X_val, y_val)
    with mlflow.start_run(run_name=model_type):
        # TODO 1: log parameters: model_type, random_state, train_rows.
        mlflow.log_param("model_type", model_type)
        mlflow.log_param("random_state", RANDOM_STATE)
        mlflow.log_param("train_rows", train_rows)
        # TODO 2: log each metric with the name f"validation_{name}".
        for key, value in metrics.items():
            mlflow.log_metric(f"validation_{key}", value)
        # TODO 3: write metrics to day12_metrics.txt and log it as an artifact.
        report = Path("day12_metics.txt")
        report.write_text(
            "\n".join(f"{name}: {value:.3f}" for name, value in metrics.items())
        )
        mlflow.log_artifact(str(report))

        
        print(model_type, "run ID:", mlflow.active_run().info.run_id)
    for name, value in metrics.items():
        print(f"{model_type} validation {name}: {value:.3f}")
    return metrics


def main():
    mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("churn")
    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    logistic = train_model(X_train, y_train)
    track_run(logistic, "logistic-regression", X_val, y_val, len(X_train))

    forest = Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    forest.fit(X_train, y_train)
    track_run(forest, "random-forest", X_val, y_val, len(X_train))


if __name__ == "__main__":
    main()
