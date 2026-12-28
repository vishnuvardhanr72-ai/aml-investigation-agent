# AML Investigation Agent

A tool that helps bank analysts review anti-money laundering (AML) alerts.
It finds unusual customers, gathers the evidence and drafts a report.
**A person always makes the final decision.**

![Web page showing one alert and its evidence](images/web_page.png)

> Work in progress. All customers, payments and policies are made up.

## The problem

For each alert, an analyst has to collect payments, compare them with the
customer's income, check the policy and write a report. This takes time,
and many alerts turn out to be harmless.

## How it works

1. **Find:** Python flags customers who received more than 2 times their
   monthly income and sent more than 70% of it out again.
2. **Gather:** Python lists each payment and picks the policy warning signs
   that match.
3. **Suggest:** a local AI model reads each payment name and chooses a possible
   innocent reason from a fixed list, or "none".
4. **Draft:** Python writes the report and the questions still to answer.
5. **Review:** the report goes to a senior analyst.

The AI runs on the user's own computer, so customer data is not sent to an
outside AI service.

## Results

| Test | Correct | Suspicious caught | False alarms |
|---|---|---|---|
| 20 customers I used to adjust the rule | 17 (85%) | 7 of 8 | 2 |
| 30 new customers, rule not changed | 22 (73%) | 7 of 10 | 5 |

The second row is the fairer score. Flagging nobody would score 67% on it, so
the number caught and the false alarms matter more than the percentage.

The AI chose the right reason for 12 of 12 made-up payment names.

To check: `python evaluate.py`, `python evaluate.py new` and `python test_ai.py`.

## What I learned

| Problem | What I did |
|---|---|
| A work bonus would cause a false alarm | Added a check on how much money left the account |
| The rule missed someone who kept part of the money | Lowered the limit from 80% to 70% after testing |
| The AI invented amounts (£550 and £4,900) | Python now writes every number |
| The AI suggested contacting the customer, which risks tipping them off | The next step is now fixed text |
| The AI missed the money mule sign, and called a 2021 account "new" | Python now decides which warning signs match |
| The AI invented an innocent reason. With stricter rules, it missed real ones | The AI now chooses from a fixed list, and a test checks it |

The main lesson: give the AI a small job that can be tested, and let code do
the rest.

## Run it

You need Python 3.12 and [Ollama](https://ollama.com).

```
ollama pull llama3.2:3b
pip install -r requirements.txt
streamlit run app.py
```

## Limits

- The tests are small and use made-up customers, so real results may differ.
- The rule misses small amounts and people who keep most of the money.
- It flags some normal events, such as a house deposit or parents paying rent.
- A payment name can be false. "Car sale" is a clue, not proof.
- The tool only knows the types of income I listed, such as "Salary".

## Next steps

- Reduce false alarms, then test again on another new set of customers
- Compare the small local model with a stronger one
- Ask people who work in AML for feedback