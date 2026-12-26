import pandas as pd 

data = pd.DataFrame({
    "customer": ["A", "B", "C", "D", "E", "F"],
    "tenure_months": [2, 40, 5, 60, 3, 50],
    "account_closed": [1, 0, 1, 0, 1, 0],
    "churned": [1, 0, 1, 0, 1, 0],
})

prediction = data["account_closed"]
correct = (prediction == data["churned"]).sum()
print(data)
print(f"Correct: {correct} of {len(data)}")
print(f"Accuracy: {correct / len(data)}")