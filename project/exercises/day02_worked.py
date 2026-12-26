import pandas as pd

df = pd.read_csv("../data/churn.csv")

X = df.drop(columns=["customer_id", "churned"])
y = df["churned"]
print(X.shape)
print(y.shape)
print(X.head(3))
