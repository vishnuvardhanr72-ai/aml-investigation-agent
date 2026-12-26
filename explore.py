import pandas as pd

customers = pd.read_csv("data/customers.csv")
transactions = pd.read_csv("data/transactions.csv")

money_in = transactions[transactions["direction"] == "in"]

totals = money_in.groupby("customer_id")["amount"].sum().reset_index()

report = customers.merge(totals, on="customer_id")

report["ratio"] = report["amount"] / report["monthly_income"]

alerts = report[report["ratio"] > 2]

print(report[["name", "monthly_income", "amount", "ratio"]])
print("ALERTS:")
print(alerts[["name", "occupation", "amount", "ratio"]])