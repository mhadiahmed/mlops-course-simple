import utils

df = utils.load_data_frame()

print(df["churned"].mean())
print(df["churned"].value_counts())
print(df["contract_type"].value_counts())
