import pandas as pd

from ai_report import write_report, check_amounts
from detect import build_report, find_alerts

customers = pd.read_csv("data/customers.csv")
transactions = pd.read_csv("data/transactions.csv")

report = build_report(customers, transactions)
alerts = find_alerts(report)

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