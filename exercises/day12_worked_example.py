
import mlflow

mlflow.set_tracking_uri("file:./mlruns")
mlflow.set_experiment("churn-worked-example")

with mlflow.start_run(run_name="tiny-example"):
    mlflow.log_param("model_type", "example")
    mlflow.log_metric("accuracy", 0.793)
    print("Run ID:", mlflow.active_run().info.run_id)

