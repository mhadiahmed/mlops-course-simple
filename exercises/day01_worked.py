import pandas as pd

df = pd.read_csv("../data/churn.csv")
many_tickets = df[df["support_tickets"] >= 3]
no_tickets = df[df["support_tickets"] == 0]
print(len(many_tickets))
print(many_tickets["churned"].mean())
print(len(no_tickets))
print(no_tickets["churned"].mean())