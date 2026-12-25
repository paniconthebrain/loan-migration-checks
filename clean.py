"""Turn raw text rows into typed rows. A row that can't be fixed is rejected, never guessed."""
from datetime import datetime
from decimal import Decimal, InvalidOperation


def parse_amount(text):
    try:
        return Decimal(text.replace(",", "").strip())
    except InvalidOperation:
        raise ValueError(f"bad amount '{text}'") from None


def parse_date(text, date_format):
    try:
        return datetime.strptime(text.strip(), date_format).date()
    except ValueError:
        raise ValueError(f"bad date '{text}'") from None


def parse_name(text):
    return " ".join(text.split()).title() or None


def clean_loan(row, date_format):
    loan_no, name, disbursed, principal, balance = row
    return (loan_no.strip(), parse_name(name), parse_date(disbursed, date_format),
            parse_amount(principal), parse_amount(balance))


def clean_repayment(row, date_format):
    receipt_no, loan_no, paid_on, amount = row
    return (receipt_no.strip(), loan_no.strip(), parse_date(paid_on, date_format),
            parse_amount(amount))


def clean_rows(rows, cleaner, date_format):
    """Return (good rows, exact duplicates, rejected rows as (key, reason))."""
    good, duplicates, rejected = {}, [], []
    for raw in rows:
        try:
            row = cleaner(raw, date_format)
        except ValueError as error:
            rejected.append((raw[0], str(error)))
            continue
        key = row[0]
        if key not in good:
            good[key] = row
        elif good[key] == row:
            duplicates.append(row)
        else:
            rejected.append((key, "same number, different values"))
    return list(good.values()), duplicates, rejected
