import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import utils

NUMERIC = ["tenure_months", "monthly_charges", "support_tickets",
           "late_payments", "usage_hours"]
CATEGORICAL = ["contract_type"]


def split(df, numeric):
    X = df[numeric + CATEGORICAL]
    y = df["churned"]
    X_train, X_temp, y_train, y_temp = train_test_split(
        X, y, test_size=0.4, random_state=42, stratify=y)
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42, stratify=y_temp)
    return X_train, X_val, y_train, y_val


def make_pipeline(model, numeric):
    preprocess = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([("preprocess", preprocess), ("model", model)])


def report(name, model, X, y):
    predictions = model.predict(X)
    probabilities = model.predict_proba(X)[:, 1]
    print(
        f"{name}: accuracy={accuracy_score(y, predictions):.3f} "
        f"precision={precision_score(y, predictions, zero_division=0):.3f} "
        f"recall={recall_score(y, predictions):.3f} "
        f"roc_auc={roc_auc_score(y, probabilities):.3f}"
    )


df = utils.load_data_frame()

# Step 1 TODO: split df with NUMERIC.
X_train, X_val, y_train, y_val = split(df, NUMERIC)
# Train a dummy model. Report train and validation.
model = DummyClassifier(strategy="most_frequent")
model.fit(X_train, y_train)
report("Dummy Model", model,X_train, y_train)
report("Dummy Model", model,X_val, y_val)
# Train logistic regression. Report train and validation.
modelLogistic = make_pipeline(LogisticRegression(), NUMERIC)
modelLogistic.fit(X_train, y_train)
report("Logistic Model", modelLogistic, X_train, y_train)
report("Logistic Model", modelLogistic, X_val, y_val)

# Step 2 TODO: make a copy of df called leaked.
leaked = df.copy()
# Add a new column: cancellation_fee = churned * 50.
leaked["cancellation_fee"] = leaked["churned"] * 50
# Split with NUMERIC + ["cancellation_fee"].
leaked_numeric = NUMERIC + ["cancellation_fee"]
X_train_l, X_val_l, y_train_l, y_val_l = split(leaked, leaked_numeric)
# Train logistic regression. Report validation only.
leaked_model = make_pipeline(LogisticRegression(), leaked_numeric)
leaked_model.fit(X_train_l, y_train_l)
report("Leaked Model", leaked_model, X_val_l, y_val_l)
