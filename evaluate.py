import pandas as pd

from detect import build_report, find_alerts

customers = pd.read_csv("data/test_customers.csv")
transactions = pd.read_csv("data/test_transactions.csv")

report = build_report(customers, transactions)
alerts = find_alerts(report)

report["flagged"] = report["customer_id"].isin(alerts["customer_id"])
report["is_suspicious"] = report["suspicious"] == "yes"

caught = report[report["flagged"] & report["is_suspicious"]]
missed = report[~report["flagged"] & report["is_suspicious"]]
false_alarms = report[report["flagged"] & ~report["is_suspicious"]]
correct = report[report["flagged"] == report["is_suspicious"]]

print(f"Customers tested: {len(report)}")
print(f"Correct: {len(correct)} ({len(correct) / len(report):.0%})")
print(f"Suspicious customers caught: {len(caught)} of {len(caught) + len(missed)}")

columns = ["name", "occupation", "ratio", "out_share"]
print("\nMISSED (suspicious but not flagged):")
print(missed[columns])
print("\nFALSE ALARMS (normal but flagged):")
print(false_alarms[columns])