import re

import ollama


def write_facts(customer, evidence):
    lines = []
    for _, payment in evidence.iterrows():
        lines.append(
            f"- {payment['date']}: £{payment['amount']:,} {payment['direction']}, "
            f"{payment['other_party']} ({payment['transaction_id']})"
        )
    payments = "\n".join(lines)

    return f"""**What happened**
{payments}

**Why it is unusual**
- Occupation: {customer['occupation']}
- Account opened: {customer['account_opened']}
- Money in was £{customer['amount']:,.0f}, which is {customer['ratio']:.1f} times the monthly income of £{customer['monthly_income']:,.0f}.
- Money out was £{customer['amount_out']:,.0f}, which is {customer['out_share']:.0%} of the money in."""


def write_explanation(facts):
    with open("policy/warning_signs.md", encoding="utf-8") as file:
        policy = file.read()

    prompt = f"""You are helping a bank analyst review an alert.

BANK POLICY:
{policy}

ALERT:
{facts}

Write two short sections with these headings:
**What this pattern could mean**
**What we do not know**

RULES:
- In the first section, name the policy warning signs that match, with their codes, such as W1.
- Also mention one possible innocent reason from the policy.
- Do not write any amounts or percentages. They are already in the report.
- Do not say the customer is guilty.
- Do not recommend any action.
- Treat the facts above as true. Do not question them.
- Do not guess about the customer's wealth, honesty or character.
- Write no more than two sentences in each section."""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    return response["message"]["content"]


def write_report(customer, evidence):
    facts = write_facts(customer, evidence)
    explanation = write_explanation(facts)
    next_step = """**Suggested next step**
Send to a senior analyst for review. Do not contact the customer about this alert."""
    return f"{facts}\n\n{explanation}\n\n{next_step}"


def check_amounts(text, customer, evidence):
    allowed = set(evidence["amount"])
    allowed.update([customer["monthly_income"], customer["amount"], customer["amount_out"]])

    problems = []
    for number in re.findall(r"£(\d[\d,]*)", text):
        if int(number.replace(",", "")) not in allowed:
            problems.append("£" + number.strip(","))
    return problems