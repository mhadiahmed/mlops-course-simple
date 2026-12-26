import utils

df = utils.load_data_frame()
print(df["monthly_charges"].mean())
print(df["support_tickets"].value_counts())
