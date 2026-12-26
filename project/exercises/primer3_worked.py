import utils

df = utils.load_data_frame()
many_tickits = df[df["support_tickets"] >= 3]
print(len(many_tickits))
print(df.isna().sum())
