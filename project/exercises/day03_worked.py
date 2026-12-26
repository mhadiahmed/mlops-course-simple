import utils
from sklearn.model_selection import train_test_split

df = utils.load_data_frame()

feature_columns = df.drop(columns=["customer_id", "churned"]).columns.tolist()
X = df[feature_columns]
y = df["churned"]

X_train, X_rest, y_train, y_rest = train_test_split(
    X, y, test_size=0.4, stratify=y, random_state=42
)

X_val, X_test, y_val, y_test = train_test_split(
    X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42
)
print(X_train.shape)
print(X_val.shape)
print(X_test.shape)
print(y_train.mean())
print(y_val.mean())
print(y_test.mean())
