import json
import re

import ollama

from detect import INCOME, match_signs

REASONS = ["selling a car", "family gift", "work bonus", "shared trip", "none"]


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


def read_policy(signs):
    # Keep only the warning signs that match
    with open("policy/warning_signs.md", encoding="utf-8") as file:
        parts = file.read().strip().split("\n\n")
    return [part.replace("\n", " ") for part in parts if part[:2] in signs]


def find_reason(payment_name):
    # The AI must choose one reason from the list
    prompt = f"""Choose the reason that a bank payment name describes.

Reasons: {", ".join(REASONS)}

Examples:
"Sold my Ford" = selling a car
"Birthday present from Gran" = family gift
"Year end bonus" = work bonus
"Holiday money from mates" = shared trip
"J Smith" = none
"Bank transfer" = none

If the name is only a person's name, choose none.

Payment name: {payment_name}"""

    response = ollama.chat(
        model="llama3.2:3b",
        messages=[{"role": "user", "content": prompt}],
        format={
            "type": "object",
            "properties": {"reason": {"type": "string", "enum": REASONS}},
            "required": ["reason"],
        },
        options={"temperature": 0},
    )
    return json.loads(response["message"]["content"])["reason"]


def names_to_explain(evidence):
    # Names on the money coming in, without normal income
    money_in = evidence[evidence["direction"] == "in"]
    return money_in[~money_in["other_party"].isin(INCOME)]["other_party"].unique()


def write_reasons(evidence):
    lines = []
    for name in names_to_explain(evidence):
        reason = find_reason(name)
        if reason != "none":
            lines.append(f'- "{name}" could mean: {reason}. This still needs proof.')
    if not lines:
        return "- No innocent reason can be seen in the payment names."
    return "\n".join(lines)


def write_questions(evidence, signs):
    # Python writes the questions, using the real names and amounts
    money_out = evidence[evidence["direction"] == "out"]
    names = ", ".join(names_to_explain(evidence))
    biggest_out = money_out.sort_values("amount").iloc[-1]

    questions = [
        f"- What proof is there of what this money was for: {names}?",
        f"- Who received the £{biggest_out['amount']:,} ({biggest_out['other_party']}), and why?",
    ]
    if "W1" in signs:
        questions.append("- How does the customer know the people who sent the money?")
    if "W3" in signs:
        questions.append("- What did the customer say the new account was for?")
    return "\n".join(questions)


def write_report(customer, evidence):
    signs = match_signs(customer, evidence)
    sign_list = "\n".join(f"- {sign}" for sign in read_policy(signs))

    return f"""{write_facts(customer, evidence)}

**Policy warning signs that match**
{sign_list}

**Possible innocent reason (chosen by AI)**
{write_reasons(evidence)}

**What we do not know**
{write_questions(evidence, signs)}

**Suggested next step**

Send to a senior analyst for review. Do not contact the customer about this alert."""


def check_amounts(text, customer, evidence):
    allowed = set(evidence["amount"])
    allowed.update([customer["monthly_income"], customer["amount"], customer["amount_out"]])

    problems = []
    for number in re.findall(r"£(\d[\d,]*)", text):
        if int(number.replace(",", "")) not in allowed:
            problems.append("£" + number.strip(","))
    return problems