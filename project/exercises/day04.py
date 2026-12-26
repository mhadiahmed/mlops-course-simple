from pyexpat import model

import utils
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score

df = utils.load_data_frame()

feature_columns = [
    "tenure_months",
    "monthly_charges",
    "support_tickets",
    "late_payments",
    "usage_hours",
    "contract_type",
]
X = df[feature_columns]
y = df["churned"]
X_train, X_rest, y_train, y_rest = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=42
)
X_val, X_test, y_val, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42
)


model = DummyClassifier(strategy="most_frequent")
model.fit(X_train, y_train)
predictions = model.predict(X_val)

print(sum(predictions))
print(y_val.value_counts())
print(accuracy_score(y_val, predictions))
