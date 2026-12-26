import pandas as pd

customers = pd.read_csv("data/customers.csv")
transactions = pd.read_csv("data/transactions.csv")

money_in = transactions[transactions["direction"] == "in"]

totals = money_in.groupby("customer_id")["amount"].sum().reset_index()

report = customers.merge(totals, on="customer_id")

report["ratio"] = report["amount"] / report["monthly_income"]

money_out = transactions[transactions["direction"] == "out"]
out_totals = money_out.groupby("customer_id")["amount"].sum().reset_index()
out_totals = out_totals.rename(columns={"amount": "amount_out"})

report = report.merge(out_totals, on="customer_id", how="left")
report["out_share"] = report["amount_out"] / report["amount"]

alerts = report[(report["ratio"] > 2) & (report["out_share"] > 0.8)]

print(report[["name", "monthly_income", "amount", "ratio", "out_share"]])
print("ALERTS:")
print(alerts[["name", "occupation", "amount", "ratio", "out_share"]])

for _, customer in alerts.iterrows():
    evidence = transactions[transactions["customer_id"] == customer["customer_id"]]
    print(f"\nEvidence for {customer['name']}:")
    print(evidence[["transaction_id", "date", "amount", "direction", "other_party"]])