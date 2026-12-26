import utils

df = utils.load_data_frame()

late_payment = df[df["late_payments"] >= 2]
print(len(df[df["monthly_charges"] > 90]))
print(len(late_payment))
print(df["contract_type"].isna().sum())
