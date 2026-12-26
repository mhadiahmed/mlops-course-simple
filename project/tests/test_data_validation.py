import pandas as pd
import pytest

from churn_platform.data import validate_data


def make_valid_df():
    return pd.DataFrame({
        "customer_id": ["C1", "C2", "C3"],
        "tenure_months": [12, 24, 6],
        "monthly_charges": [50.0, 70.0, 90.0],
        "support_tickets": [1, 0, 3],
        "late_payments": [0, 1, 2],
        "usage_hours": [40.0, 55.0, 20.0],
        "contract_type": ["one_year", "two_year", "month_to_month"],
        "churned": [0, 0, 1],
    })


def test_valid_data_passes():
    assert validate_data(make_valid_df()) is True


def test_missing_column_fails():
    df = make_valid_df()
    df = df.drop(columns=["tenure_months"])
    with pytest.raises(ValueError, match="Missing columns"):
        validate_data(df)


def test_bad_label_fails():
    df = make_valid_df()
    df.loc[0, "churned"] = 2
    with pytest.raises(ValueError, match="Unknown churned values"):
        validate_data(df)


def test_negative_tenure_fails():
    df = make_valid_df()
    df.loc[0, 'tenure_months'] = -5
    with pytest.raises(ValueError, match="must be between"):
        validate_data(df)


def test_unknown_contract_fails():
    df = make_valid_df()
    df.loc[1, "contract_type"] = "weekly"
    with pytest.raises(ValueError, match="Unknown contract_type"):
        validate_data(df)
