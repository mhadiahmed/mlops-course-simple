import pandas as pd
from pandas import DataFrame


def load_data_frame() -> DataFrame:
    return pd.read_csv("../data/churn.csv")
