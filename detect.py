import pandas as pd

# Normal income, so not counted as money from different people
INCOME = ["Salary", "NHS salary", "Pension", "Student loan"]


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


def match_signs(customer, evidence):
    # Decide which policy warning signs match this customer
    evidence = evidence.assign(date=pd.to_datetime(evidence["date"]))
    money_in = evidence[evidence["direction"] == "in"]
    money_out = evidence[evidence["direction"] == "out"]
    signs = []

    # W1: two or more people paid in during the 7 days before the biggest payment out
    biggest_out = money_out.sort_values("amount").iloc[-1]
    gap = (biggest_out["date"] - money_in["date"]).dt.days
    recent = money_in[(gap >= 0) & (gap <= 7) & ~money_in["other_party"].isin(INCOME)]
    if recent["other_party"].nunique() >= 2 and customer["out_share"] > 0.7:
        signs.append("W1")

    # W2: money in is more than twice the monthly income
    if customer["ratio"] > 2:
        signs.append("W2")

    # W3: the account was opened less than 6 months before the last payment
    opened = pd.to_datetime(customer["account_opened"])
    if opened > evidence["date"].max() - pd.DateOffset(months=6):
        signs.append("W3")

    return signs