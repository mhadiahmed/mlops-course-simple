import pandas as pd
from sklearn.ensemble import RandomForestClassifier

X = pd.DataFrame({
    "tenure_months": [2, 3, 5, 8, 40, 50, 60, 55, 4, 45,
                      6, 70, 10, 35, 7, 48, 3, 58, 12, 30],
    "support_tickets": [5, 4, 6, 3, 0, 1, 0, 0, 5, 1,
                        4, 0, 2, 1, 3, 2, 1, 0, 4, 2],
})
y = pd.Series([1, 1, 1, 1, 0, 0, 0, 0, 1, 0,
               1, 0, 0, 0, 1, 1, 0, 0, 1, 0])

model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X, y)

new_customer = pd.DataFrame({"tenure_months": [3], "support_tickets": [5]})
print("Prediction:", model.predict(new_customer))
print("Churn probability:", round(model.predict_proba(new_customer)[0][1], 3))

unsure_customer = pd.DataFrame({"tenure_months": [20], "support_tickets": [2]})
print("Prediction:", model.predict(unsure_customer))
print("Churn probability:", round(model.predict_proba(unsure_customer)[0][1], 3))
