import pandas as pd

from churn_platform.config import DATA_PATH, NUMERIC_FEATURES
from churn_platform.data import validate_data


def check(name, df):
    try:
        validate_data(df)
        print(f"{name}: passed")
    except ValueError as error:
        print(f"{name}: stopped - {error}")


df = pd.read_csv(DATA_PATH)
# TODO 1: drop the tenure_months column. check("Missing column", bad)
# df = df.drop(columns=['tenure_months'])
# TODO 2: copy df, set churned of row 0 to 2. check("Bad label", bad)
# df.loc[df["churned"] == 1, "churned"] = 2
# TODO 3: copy df, set tenure_months of row 0 to -5. check("Negative tenure", bad)
# bad = df.copy()
# bad.loc[0, "tenure_months"] = -5
# TODO 4: copy df, set contract_type of row 0 to "weekly". check("Unknown contract", bad)
# bad = df.copy()
# bad.loc[0, "contract_type"] = "weekly"
# TODO 5: copy df, set monthly_charges of row 0 to None. check("Missing value", bad)
# bad = df.copy()
# bad.loc[0, "monthly_charges"] = None
# TODO 6: copy df, add a column extra_column with value 1. check("Extra column", bad)
bad = df.copy()
bad["extra_column"] = 1

check("Good data", bad)
