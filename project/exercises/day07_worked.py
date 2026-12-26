import pandas as pd
import utils
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score
)

df =  utils.load_data_frame()
feature_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours", "contract_type"]
X = df[feature_columns]
y = df["churned"]
X_train, X_rest, y_train, y_rest = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42)



numeric_columns = ["tenure_months", "monthly_charges", "support_tickets",
                   "late_payments", "usage_hours"]
prep = ColumnTransformer([
    ("num", StandardScaler(), numeric_columns),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["contract_type"]),
])
model = Pipeline([
    ("prep", prep),
    ("model", LogisticRegression(max_iter=1000)),
])
model.fit(X_train, y_train)

predictions = model.predict(X_val)
probabilities = model.predict_proba(X_val)[:,1]

print(confusion_matrix(y_val, predictions))
print(precision_score(y_val, predictions))
print(recall_score(y_val, predictions))
print(f1_score(y_val, predictions))
print(roc_auc_score(y_val, probabilities))
print(probabilities[:5])
for threshold in [0.5, 0.4, 0.3, 0.2]:
    flagged = (probabilities >= threshold).astype(int)
    print(threshold, sum(flagged),
          round(precision_score(y_val, flagged), 3),
          round(recall_score(y_val, flagged), 3))