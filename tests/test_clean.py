from datetime import date
from decimal import Decimal

import pytest

from clean import clean_loan, clean_rows, parse_amount, parse_date, parse_name

ROW = ("KTM-00001", " asha  RAI ", "05/01/2026", "20,000.00", "15,000.50")
DMY = "%d/%m/%Y"


def test_loan_is_typed_and_tidied():
    assert clean_loan(ROW, DMY) == (
        "KTM-00001", "Asha Rai", date(2026, 1, 5), Decimal("20000.00"), Decimal("15000.50"))


def test_blank_name_becomes_null():
    assert parse_name("   ") is None


@pytest.mark.parametrize("text", ["", "31/02/2025", "0000-00-00"])
def test_impossible_dates_are_refused(text):
    with pytest.raises(ValueError):
        parse_date(text, DMY)


def test_bad_amount_is_refused():
    with pytest.raises(ValueError):
        parse_amount("abc")


def test_exact_copy_is_dropped_but_a_conflict_is_rejected():
    conflict = (*ROW[:4], "1.00")
    good, duplicates, rejected = clean_rows([ROW, ROW, conflict], clean_loan, DMY)
    assert (len(good), len(duplicates)) == (1, 1)
    assert rejected == [("KTM-00001", "same number, different values")]
