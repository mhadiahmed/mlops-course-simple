import utils
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder


df = utils.load_data_frame()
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

prep  = ColumnTransformer([
    ("num", StandardScaler(),  numeric_columns),
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["contract_type"]),
])

model = Pipeline([
    ("prep", prep),
    ("model", LogisticRegression(max_iter=1000)),
])

model.fit(X_train, y_train)

predictions = model.predict(X_val)
print(sum(predictions))
print(accuracy_score(y_val, predictions))