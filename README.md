# AML Investigation Agent

A tool that helps bank analysts review anti-money laundering (AML) alerts.
It finds unusual customers, gathers the evidence and drafts a report.
**A person always makes the final decision.**

> Work in progress. All customers, payments and policies are made up.

## The problem

For each alert, an analyst has to collect payments, compare them with the
customer's income, check the policy and write a report. This takes time,
and many alerts turn out to be harmless.

## How it works

1. **Find:** flags customers who received more than 2 times their monthly
   income and sent more than 70% of it out again.
2. **Gather:** lists each payment with its transaction ID.
3. **Explain:** a local AI model compares the case with the bank policy.
4. **Check:** Python looks for any amount that is not in the evidence.
5. **Review:** the report goes to a senior analyst.

## Results

On 20 made-up test customers, the rule got 17 right (85%) and caught
7 of 8 suspicious customers. Run `python evaluate.py` to check.

## What I learned

| Problem | What I did |
|---|---|
| A work bonus would cause a false alarm | Added a check on how much money left the account |
| The rule missed someone who kept part of the money | Lowered the limit from 80% to 70% after testing |
| The AI invented amounts (£550 and £4,900) | Python now writes every number, and a check looks for wrong ones |
| The AI suggested contacting the customer, which risks tipping them off | The next step is now fixed text, not written by the AI |
| The AI missed the money mule pattern | Gave it a policy document with warning signs |

## Run it

You need Python 3.12 and [Ollama](https://ollama.com).

```
ollama pull llama3.2:3b
pip install -r requirements.txt
python explore.py
```

## Limits

- The test is small, and I adjusted the rule using the same 20 customers,
  so the score on new customers may be lower.
- The amount check cannot find other mistakes, such as a wrong explanation.
- Two normal customers are still flagged: a car sale and a group trip.

## Next steps

- Add a simple web page for analysts
- Test on new customers the rule has not seen
- Compare the small local model with a stronger one