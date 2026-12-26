
# 1. Set the tracking URI to `file:./mlruns`. Make an `MlflowClient`. 
# 2. Get the current champion version with `get_model_version_by_alias`.
# 3. List versions with `search_model_versions`.
#    The candidate is the largest version number.
# 4. Print the champion version and the candidate version.
# 5. Set the `champion` alias to the candidate. Print a message.
# 6. Set the `champion` alias back to the old champion version. Print a message.
# 7. Load the model with `mlflow.sklearn.load_model("models:/churn-model@champion")`.
#    Print the type name: `type(model).__name__`.

import mlflow
from mlflow.tracking import MlflowClient

MODEL_NAME = "churn-model"

mlflow.set_tracking_uri("file:./mlruns")
client = MlflowClient()

champion = client.get_model_version_by_alias(MODEL_NAME, "champion")
versions = client.search_model_versions(f"name = '{MODEL_NAME}'")

candidate = max(int(version.version) for version in versions)


print(f"Champion before drill: version {champion.version}")
print(f"Candidate version: {candidate}")

client.set_registered_model_alias(MODEL_NAME, "champion", str(candidate))

print(f"Champion during drill: version {candidate}")


client.set_registered_model_alias(MODEL_NAME, "champion", str(champion.version))
print(f"Champion after rollback: version {champion.version}")


model = mlflow.sklearn.load_model("models:/churn-model@champion")

print(f"Loaded model type: {type(model).__name__}")
