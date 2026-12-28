import pandas as pd
import streamlit as st

from ai_report import write_report, check_amounts
from detect import build_report, find_alerts

st.title("AML Investigation Agent")
st.caption("All customers and payments are made up. A person always makes the final decision.")

customers = pd.read_csv("data/test_customers.csv")
transactions = pd.read_csv("data/test_transactions.csv")

report = build_report(customers, transactions)
alerts = find_alerts(report)

st.write(f"**{len(alerts)} alerts** from {len(report)} customers")

name = st.selectbox("Choose an alert", alerts["name"])
customer = alerts[alerts["name"] == name].iloc[0]
evidence = transactions[transactions["customer_id"] == customer["customer_id"]]

left, middle, right = st.columns(3)
left.metric("Monthly income", f"£{customer['monthly_income']:,.0f}")
middle.metric("Money in", f"£{customer['amount']:,.0f}", f"{customer['ratio']:.1f} times income", delta_color="off", delta_arrow="off")
right.metric("Money out", f"£{customer['amount_out']:,.0f}", f"{customer['out_share']:.0%} of money in", delta_color="off", delta_arrow="off")
st.subheader("Evidence")
st.dataframe(evidence[["transaction_id", "date", "amount", "direction", "other_party"]], hide_index=True)

if st.button("Write report"):
    with st.spinner("The AI is writing. This can take a minute."):
        text = write_report(customer, evidence)

    st.subheader("Draft report")
    st.markdown(text)

    problems = check_amounts(text, customer, evidence)
    if problems:
        st.error(f"Amounts not in the evidence: {', '.join(problems)}")
    else:
        st.success("Amount check passed")