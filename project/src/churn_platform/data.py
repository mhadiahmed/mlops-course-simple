"""Load, check, and split the data. Completed Days 10-11.

A data contract is a list of rules the data must follow.
If a rule breaks, we stop with a clear error.
We do not train on bad data.
"""
import pandas as pd

from churn_platform.config import DATA_PATH


def load_data(path=DATA_PATH):
    """Read the CSV file into a DataFrame (a table).

    TODO (Day 11): validate the data before you return it.
    """
    return pd.read_csv(path)


def validate_data(df):
    """Check the data contract. Return True if data is good.

    Raise ValueError with a clear message if data is bad.
    """
    # TODO (Day 11): check columns match EXPECTED_COLUMNS exactly.
    # TODO (Day 11): check customer_id has no duplicates.
    # TODO (Day 11): check numeric values are present and in range.
    # TODO (Day 11): check contract_type values are allowed.
    # TODO (Day 11): check churned values are only 0 and 1.
    raise NotImplementedError("Complete validate_data on Day 11")


# Same function, second name. Some tools use this name.
validate_dataframe = validate_data


def split_data(df):
    """Split into train / validation / test (60/20/20, seeded).

    Return X_train, X_val, X_test, y_train, y_val, y_test.
    Order matters: first split 60/40, then split the 40 in half.
    """
    # TODO (Day 10): write the split exactly as in Day 3.
    raise NotImplementedError("Complete split_data on Day 10")
