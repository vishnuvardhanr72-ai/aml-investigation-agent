from ai_report import find_reason

# Payment names and the answer we expect
TESTS = {
    "P Grant": "none",
    "S Bell": "none",
    "G Frost": "none",
    "H Reed": "none",
    "Shop sales": "none",
    "Car sale": "selling a car",
    "Friends for trip": "shared trip",
    "Family gift": "family gift",
    "Employer bonus": "work bonus",
    "Sale of my old van": "selling a car",
    "Ski weekend share": "shared trip",
    "Wedding gift from Mum": "family gift",
}

correct = 0
for name, expected in TESTS.items():
    answer = find_reason(name)
    if answer == expected:
        correct += 1
        print(f"OK     {name}: {answer}")
    else:
        print(f"WRONG  {name}: {answer} (expected {expected})")

print(f"\nCorrect: {correct} of {len(TESTS)}")