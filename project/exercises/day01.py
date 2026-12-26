import utils

df = utils.load_data_frame()

print(df.shape)
print(df["churned"].mean())
print(df.isna().sum())
one_year = df[df["tenure_months"] < 12]
print(len(one_year), one_year["churned"].mean())
print("one year filter")
for_years = df[df["tenure_months"] >= 48]
print(len(for_years), for_years["churned"].mean())
print("4 year filter")

late_payment = df[df["late_payments"] >= 1]
print("late payment by 1")
print(len(late_payment), late_payment["churned"].mean())

late_payment_0 = df[df["late_payments"] == 0]
print("late payment by 0")
print(len(late_payment_0), late_payment_0["churned"].mean())

print("all data grouped by contract type and got the avarage of each based on that")
print(df.groupby("contract_type")["churned"].mean())
