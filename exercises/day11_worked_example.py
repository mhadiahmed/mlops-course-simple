
import pandas as pd


def validate_orders(df):
    if "order_id" not in df.columns:
        raise ValueError("Missing columns: ['order_id']")
    if "amount" not in df.columns:
        raise ValueError("Missing columns: ['amount']")
    if df["amount"].isna().any():
        raise ValueError("Missing values in amount")
    if df["amount"].min() < 0:
        raise ValueError("Column amount must be 0 or more")
    return True


good = pd.DataFrame({"order_id": [1, 2], "amount": [10.0, 25.5]})
print("Good data passed:", validate_orders(good))

bad = pd.DataFrame({"order_id": [1, 2], "amount": [10.0, -5.0]})
try:
    validate_orders(bad)
except ValueError as error:
    print("Bad data stopped:", error)
