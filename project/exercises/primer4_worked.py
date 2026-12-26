import numpy as np
import utils

df = utils.load_data_frame()
print(df.groupby("contract_type")["tenure_months"].mean())

scores = np.array([10, 20, 30])
print(scores)
print(np.mean(scores))

rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=5))
