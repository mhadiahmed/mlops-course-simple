
import mlflow
import mlflow.sklearn as mlflow_sklearn
from mlflow.tracking import MlflowClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from churn_platform.config import RANDOM_STATE
from churn_platform.data import load_data, split_data
from churn_platform.evaluate import evaluate_model
from churn_platform.features import build_preprocessor
from churn_platform.train import train_model

MODEL_NAME = "churn-model"
MIN_ROC_AUC = 0.77
MIN_RECALL = 0.30


def should_promote(metrics, champion_metrics):
    # TODO 1: write the three criteria checks from the worked example.
    if metrics["roc_auc"] < MIN_ROC_AUC:
        return False
    if metrics["recall"] < MIN_RECALL:
        return False
    return  not (champion_metrics is not None and metrics["roc_auc"] <= champion_metrics["roc_auc"])


def register(model, model_type, metrics):
    with mlflow.start_run(run_name=f"register-{model_type}"):
        mlflow.log_param("model_type", model_type)
        mlflow.log_param("random_state", RANDOM_STATE)
        for name, value in metrics.items():
            mlflow.log_metric(f"validation_{name}", value)
        # TODO 2: log and register the model with MODEL_NAME.
        mlflow_sklearn.log_model(model, name="model", registered_model_name=MODEL_NAME, skops_trusted_types=["sklearn.tree._tree.Tree"])
    client = MlflowClient()
    versions = client.search_model_versions(f"name = '{MODEL_NAME}'")
    return max(int(version.version) for version in versions)


def main():
    mlflow.set_tracking_uri("file:./mlruns")
    mlflow.set_experiment("churn")
    client = MlflowClient()

    df = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(df)

    logistic = train_model(X_train, y_train)
    logistic_metrics = evaluate_model(logistic, X_val, y_val)
    logistic_version = register(logistic, "logistic-regression", logistic_metrics)
    print(f"Logistic registered as version {logistic_version}")
    print(f"Logistic validation roc_auc: {logistic_metrics['roc_auc']:.3f}")
    print(f"Logistic validation recall: {logistic_metrics['recall']:.3f}")
    if should_promote(logistic_metrics, None):
        # TODO 3: set the champion alias to logistic_version.
        client.set_registered_model_alias(MODEL_NAME, "champion", str(logistic_version))
        print(f"Promoted version {logistic_version} to champion")

    forest = Pipeline([
        ("preprocess", build_preprocessor()),
        ("model", RandomForestClassifier(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1)),
    ])
    forest.fit(X_train, y_train)
    forest_metrics = evaluate_model(forest, X_val, y_val)
    forest_version = register(forest, "random-forest", forest_metrics)
    print(f"Random forest registered as version {forest_version}")
    print(f"Random forest validation roc_auc: {forest_metrics['roc_auc']:.3f}")
    print(f"Random forest validation recall: {forest_metrics['recall']:.3f}")
    if should_promote(forest_metrics, logistic_metrics):
        # TODO 4: set the champion alias to forest_version.
        client.set_registered_model_alias(MODEL_NAME, "champion", str(forest_version))
        print(f"Promoted version {forest_version} to champion")
    else:
        print(f"Version {forest_version} not promoted: criteria not met")

    champion = client.get_model_version_by_alias(MODEL_NAME, "champion")
    print(f"Champion is version {champion.version}")


if __name__ == "__main__":
    main()
