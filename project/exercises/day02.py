import utils

df = utils.load_data_frame()

X_numeric = df.drop(columns=["customer_id", "churned", "contract_type"])

y = df["churned"]

print(X_numeric.shape)
print(y.shape)
print(X_numeric.head(3))
