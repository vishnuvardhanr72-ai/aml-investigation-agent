def build_report(customers, transactions):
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
    return report


def find_alerts(report):
    # Flag customers who received a lot and sent most of it out
    return report[(report["ratio"] > 2) & (report["out_share"] > 0.7)]