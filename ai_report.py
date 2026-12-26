import re

import ollama


def write_report(customer, evidence):
    prompt = f"""You are helping a bank analyst review an alert.

FACTS (already calculated, do not change them):
- Customer: {customer['name']}, {customer['occupation']}
- Monthly income: £{customer['monthly_income']:,.0f}
- Total money in: £{customer['amount']:,.0f} ({customer['ratio']:.1f} times monthly income)
- Total money out: £{customer['amount_out']:,.0f} ({customer['out_share']:.0%} of money in)

TRANSACTIONS:
{evidence.to_string(index=False)}

RULES:
- Use only the facts above. Do not calculate new numbers.
- Give the transaction ID for each payment you mention.
- Do not say the customer is guilty.
- In "Why it is unusual", compare total money in with monthly income, and say what share of the money went out.
- In "Suggested next step", recommend review by a senior analyst. Do not suggest contacting the customer.

Write a short report with these headings:
What happened, Why it is unusual, What we do not know, Suggested next step."""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return response["message"]["content"]


def check_amounts(text, customer, evidence):
    allowed = set(evidence["amount"])
    allowed.update([customer["monthly_income"], customer["amount"], customer["amount_out"]])

    problems = []
    for number in re.findall(r"£(\d[\d,]*)", text):
        if int(number.replace(",", "")) not in allowed:
            problems.append("£" + number.strip(","))
    return problems