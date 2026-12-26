"""Load, check, and split the data. Completed Days 10-11.

A data contract is a list of rules the data must follow.
If a rule breaks, we stop with a clear error.
We do not train on bad data.
"""
import pandas as pd  # noqa: I001
from sklearn.model_selection import train_test_split

from churn_platform.config import (ALLOWED_CONTRACT_TYPES,
                                   ALLOWED_LABEL_VALUES, DATA_PATH,
                                   EXPECTED_COLUMNS, FEATURES, IDENTIFIER,
                                   LABEL, NUMERIC_FEATURES, NUMERIC_RANGES,
                                   RANDOM_STATE)


def load_data(path=DATA_PATH):
    """Read the CSV file into a DataFrame (a table).
    """
    df = pd.read_csv(path)
    validate_data(df)

    return df


def validate_data(df):
    """Check the data contract. Return True if data is good.

    Raise ValueError with a clear message if data is bad.
    """
    missing = [col for col in EXPECTED_COLUMNS if col not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    extra = [col for col in df.columns if col not in EXPECTED_COLUMNS]
    if extra:
        raise ValueError(f"Unexpected columns: {extra}")

    if df.empty:
        raise ValueError("Data is empty: 0 rows")

    for col in EXPECTED_COLUMNS:
        null_count = int(df[col].isna().sum())
        if  null_count > 0:
            raise ValueError(f"Missing values in {col}: {null_count}")

    if df[IDENTIFIER].duplicated().any():
        raise ValueError(f"Duplicate values in {IDENTIFIER}")

    
    for column in NUMERIC_FEATURES + [LABEL]:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(f"Column {column} must be numeric")

    for column,(low, high) in NUMERIC_RANGES.items():
        if not df[column].between(low, high).all():
            raise ValueError(f"Column {column} must be between {low} and {high}")

    bad_contract_type = sorted(set(df["contract_type"]) - ALLOWED_CONTRACT_TYPES)
    if bad_contract_type:
        raise ValueError(f"Unknown contract_type values: {bad_contract_type}")

    bad_lables = sorted(set(df[LABEL]) - ALLOWED_LABEL_VALUES)
    if bad_lables:
        raise ValueError(f"Unknown churned values: {bad_lables}")

    return True


# Same function, second name. Some tools use this name.
validate_dataframe = validate_data


def split_data(df):
    """Split into train / validation / test (60/20/20, seeded).

    Return X_train, X_val, X_test, y_train, y_val, y_test.
    Order matters: first split 60/40, then split the 40 in half.
    """
    # TODO (Day 10): write the split exactly as in Day 3.
    X = df[FEATURES]
    y = df[LABEL]
    
    X_train, X_rest, y_train, y_rest = train_test_split(X, y, test_size=0.4, random_state=RANDOM_STATE, stratify=y)
    X_val, X_test, y_val, y_test = train_test_split(X_rest, y_rest, test_size=0.5, random_state=RANDOM_STATE, stratify=y_rest)
    # raise NotImplementedError("Complete split_data on Day 10")
    return X_train, X_val, X_test, y_train, y_val, y_test
