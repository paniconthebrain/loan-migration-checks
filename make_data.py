"""Make fake loan records and plant known errors in them.

The run date is the random seed, so the same date always gives the same data.
Everything is stored as text, the way old systems often export it.
"""
import random
from collections import Counter
from datetime import timedelta

FIRST = ["Asha", "Bikash", "Chandra", "Deepa", "Gita", "Hari", "Kiran", "Laxmi", "Maya", "Nabin"]
LAST = ["Gurung", "Karki", "Lama", "Rai", "Shrestha", "Tamang", "Thapa", "Magar"]


def make_branch(prefix, date_format, run_date, loans=250):
    """Return (loan rows, repayment rows, count of each planted error)."""
    rng = random.Random(f"{prefix}-{run_date}")
    planted = Counter()
    loan_rows, repayment_rows = [], []

    # Give each error its own loans, so one error never hides another.
    numbers = list(range(1, loans + 1))
    rng.shuffle(numbers)

    def pick(low, high):
        count = rng.randint(low, high)
        chosen = set(numbers[:count])
        del numbers[:count]
        return chosen

    wrong_balance, no_name = pick(2, 8), pick(1, 5)
    bad_date, early_payment = pick(1, 4), pick(1, 4)
    duplicated = pick(2, 6)

    receipt = 0

    def add_repayment(loan_no, paid_on, amount):
        nonlocal receipt
        receipt += 1
        repayment_rows.append((f"{prefix}-R{receipt:05}", loan_no,
                               paid_on.strftime(date_format), f"{amount:,.2f}"))

    for n in range(1, loans + 1):
        loan_no = f"{prefix}-{n:05}"
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        principal = rng.randrange(20, 501) * 1000
        disbursed = run_date - timedelta(days=rng.randint(60, 700))
        instalment = principal // 24
        months = min((run_date - disbursed).days // 30, 23)

        if n in bad_date:
            months = 0
        balance = principal
        for month in range(1, months + 1):
            add_repayment(loan_no, disbursed + timedelta(days=30 * month), instalment)
            balance -= instalment
        if n in early_payment:
            add_repayment(loan_no, disbursed - timedelta(days=rng.randint(1, 20)), 500)
            balance -= 500
            planted["repayment_before_loan"] += 1

        disbursed_text = disbursed.strftime(date_format)
        if n in bad_date:
            disbursed_text = rng.choice(["", "31/02/2025", "0000-00-00"])
            planted["rejected"] += 1
        if n in wrong_balance:
            balance += rng.choice([-1, 1]) * rng.randint(100, 5000)
            planted["balance_mismatch"] += 1
        if n in no_name:
            name = rng.choice(["", "  "])
            planted["missing_name"] += 1
        else:
            # Untidy, but fixable: stray spaces and mixed case.
            name = rng.choice([name, name.upper(), f" {name} ", name.lower()])

        row = (loan_no, name, disbursed_text, f"{principal:,.2f}", f"{balance:,.2f}")
        loan_rows.append(row)
        if n in duplicated:
            loan_rows.append(row)
            planted["duplicates"] += 1

    for i in range(rng.randint(1, 5)):
        add_repayment(f"{prefix}-9{i:04}", run_date - timedelta(days=rng.randint(1, 60)), 1000)
        planted["orphan_repayment"] += 1

    rng.shuffle(loan_rows)
    rng.shuffle(repayment_rows)
    return loan_rows, repayment_rows, planted
