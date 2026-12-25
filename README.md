# Loan migration checks

Moves loan records from MySQL and PostgreSQL into MSSQL, cleans them on the way, then uses T-SQL to find what's wrong. It runs every day on GitHub Actions and saves a [report](reports).

**All the data is fake.** A script generates it and plants a known number of errors, so each report can show whether the checks found every one.

## How it works

1. **Generate:** `make_data.py` creates two branches of loans and repayments. MySQL gets one, PostgreSQL the other, each with its own date format.
2. **Clean:** `clean.py` fixes spaces, letter case, amounts and dates. A row it can't fix is rejected with a reason, never guessed.
3. **Load:** `run.py` puts the good rows in MSSQL. `reconcile.sql` then confirms that every row read was loaded, dropped as a duplicate or rejected.
4. **Check:** each file in `checks/` is one T-SQL query that finds one kind of problem.

| Check | Finds |
| --- | --- |
| `balance_mismatch` | Balance isn't the principal minus repayments |
| `orphan_repayment` | Repayment for a loan that doesn't exist |
| `repayment_before_loan` | Repayment dated before the loan was given |
| `missing_name` | Loan with no member name |

The run fails if any row goes missing, or if a check finds a different number of errors than were planted.

## Run it

You need Docker and Python 3.13.

```
docker compose up -d
pip install -r requirements.txt
python run.py
```

Use `python run.py --date 2026-12-01` for a different day. The same date always gives the same data. To run the tests, use `pytest`.

## Limits

Balances cover principal only, with no interest or fees. Real loan data would need those, plus more checks.

The daily job starts Microsoft's SQL Server container, which uses the free Developer edition under [Microsoft's licence](https://go.microsoft.com/fwlink/?linkid=857698).
