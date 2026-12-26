import pandas as pd

from ai_report import write_report, check_amounts

customers = pd.read_csv("data/customers.csv")
transactions = pd.read_csv("data/transactions.csv")

# Add up money in and compare it with income
money_in = transactions[transactions["direction"] == "in"]
totals = money_in.groupby("customer_id")["amount"].sum().reset_index()
report = customers.merge(totals, on="customer_id")
report["ratio"] = report["amount"] / report["monthly_income"]

# Add up money out and find the share that left
money_out = transactions[transactions["direction"] == "out"]
out_totals = money_out.groupby("customer_id")["amount"].sum().reset_index()
out_totals = out_totals.rename(columns={"amount": "amount_out"})
report = report.merge(out_totals, on="customer_id", how="left")
report["out_share"] = report["amount_out"] / report["amount"]

# Flag customers who received a lot and sent most of it out
alerts = report[(report["ratio"] > 2) & (report["out_share"] > 0.8)]

print(report[["name", "monthly_income", "amount", "ratio", "out_share"]])
print("ALERTS:")
print(alerts[["name", "occupation", "amount", "ratio", "out_share"]])

# Show evidence, write a report and check it for each alert
for _, customer in alerts.iterrows():
    evidence = transactions[transactions["customer_id"] == customer["customer_id"]]
    print(f"\nEvidence for {customer['name']}:")
    print(evidence[["transaction_id", "date", "amount", "direction", "other_party"]])

    print("\nAI REPORT:")
    text = write_report(customer, evidence)
    print(text)

    problems = check_amounts(text, customer, evidence)
    if problems:
        print("\nWARNING - amounts not in the evidence:", problems)
    else:
        print("\nAmount check passed")