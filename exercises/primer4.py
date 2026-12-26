import utils
import numpy as np

df = utils.load_data_frame()
print(df.groupby("contract_type")["churned"].mean())

print(np.mean([2, 4, 6, 8]))

rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=5))
