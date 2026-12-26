import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import utils

NUMERIC = ["tenure_months", "monthly_charges", "support_tickets",
           "late_payments", "usage_hours"]
CATEGORICAL = ["contract_type"]

df = utils.load_data_frame()

X = df[NUMERIC + CATEGORICAL]
y = df["churned"]
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y, test_size=0.4, random_state=42, stratify=y)
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp)


def make_pipeline(model):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([("preprocess", preprocess), ("model", model)])


def report(name, model, X_part, y_part):
    predictions = model.predict(X_part)
    probabilities = model.predict_proba(X_part)[:, 1]
    print(
        f"{name}: accuracy={accuracy_score(y_part, predictions):.3f} "
        f"precision={precision_score(y_part, predictions, zero_division=0):.3f} "
        f"recall={recall_score(y_part, predictions):.3f} "
        f"f1={f1_score(y_part, predictions):.3f} "
        f"roc_auc={roc_auc_score(y_part, probabilities):.3f}"
    )
    print(f"{name} confusion matrix: {confusion_matrix(y_part, predictions).tolist()}")


# Step 1 TODO: train logistic regression, report validation.
model = make_pipeline(LogisticRegression(max_iter=1000))
model.fit(X_train, y_train)
report("Logistic Regression", model, X_val, y_val)
# Step 2 TODO: train a random forest with 300 trees, no depth limit.
#              Report train and validation.

forest_tree = make_pipeline(RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1))
forest_tree.fit(X_train, y_train)
report("Randome Forest1-train", forest_tree, X_train, y_train)
report("Randome Forest1-val", forest_tree, X_val, y_val)
# Step 3 TODO: train a random forest with 300 trees and max_depth=6.
#              Report train and validation.
forest_tree_2 = make_pipeline(RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1, max_depth=6))
forest_tree_2.fit(X_train, y_train)
report("Randome Forest2", forest_tree_2, X_train, y_train)
report("Randome Forest2_val", forest_tree_2, X_val, y_val)