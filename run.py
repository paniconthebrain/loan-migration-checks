"""Fill two old databases, migrate them to MSSQL, check the result, write a report."""
import argparse
import csv
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import db
from clean import clean_loan, clean_repayment, clean_rows
from make_data import make_branch

ROOT = Path(__file__).parent

# name: (connect, loan number prefix, how that system writes dates)
SOURCES = {
    "MySQL": (db.mysql, "KTM", "%d/%m/%Y"),
    "PostgreSQL": (db.postgres, "PKR", "%Y-%m-%d"),
}


def fill_source(connection, loans, repayments):
    cursor = connection.cursor()
    cursor.execute("DROP TABLE IF EXISTS loans")
    cursor.execute("DROP TABLE IF EXISTS repayments")
    cursor.execute("CREATE TABLE loans (loan_no VARCHAR(20), member_name VARCHAR(100), "
                   "disbursed_on VARCHAR(20), principal VARCHAR(20), balance VARCHAR(20))")
    cursor.execute("CREATE TABLE repayments (receipt_no VARCHAR(20), loan_no VARCHAR(20), "
                   "paid_on VARCHAR(20), amount VARCHAR(20))")
    cursor.executemany("INSERT INTO loans VALUES (%s, %s, %s, %s, %s)", loans)
    cursor.executemany("INSERT INTO repayments VALUES (%s, %s, %s, %s)", repayments)
    connection.commit()


def read_source(connection):
    cursor = connection.cursor()
    cursor.execute("SELECT loan_no, member_name, disbursed_on, principal, balance FROM loans")
    loans = cursor.fetchall()
    cursor.execute("SELECT receipt_no, loan_no, paid_on, amount FROM repayments")
    return loans, cursor.fetchall()


def query(target, path):
    target.execute(path.read_text(encoding="utf-8"))
    return target.fetchall()


def load(target, source, table, raw, cleaner, date_format):
    good, duplicates, rejected = clean_rows(raw, cleaner, date_format)
    marks = ", ".join(["%s"] * (len(good[0]) + 1))
    target.executemany(f"INSERT INTO {table} VALUES ({marks})",
                       [(row[0], source, *row[1:]) for row in good])
    if rejected:
        target.executemany("INSERT INTO rejected_rows VALUES (%s, %s, %s, %s)",
                           [(source, table, key, reason) for key, reason in rejected])
    target.execute("INSERT INTO load_log VALUES (%s, %s, %s, %s, %s)",
                   (source, table, len(raw), len(duplicates), len(rejected)))
    return Counter(rows=len(raw), duplicates=len(duplicates), rejected=len(rejected))


def write_report(folder, run_date, totals, planted, found):
    names = ["duplicates", "rejected", *sorted(p.stem for p in (ROOT / "checks").glob("*.sql"))]
    lines = [f"# {run_date}", "",
             f"{totals['rows']:,} rows read from MySQL and PostgreSQL, and moved to MSSQL. All of them are accounted for.", "",
             "| Problem | Planted | Found |", "| --- | ---: | ---: |"]
    lines += [f"| {n.replace('_', ' ').capitalize()} | {planted[n]} | {found[n]} |" for n in names]
    folder.mkdir(exist_ok=True)
    (folder / f"{run_date}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    history = folder / "history.csv"
    rows = {}
    if history.exists():
        with history.open(newline="", encoding="utf-8") as file:
            rows = {row["date"]: row for row in csv.DictReader(file)}
    rows[str(run_date)] = {"date": str(run_date), "rows": totals["rows"], **{n: found[n] for n in names}}
    with history.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, ["date", "rows", *names], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[day] for day in sorted(rows))
    return lines, names


def main(run_date, folder=ROOT / "reports"):
    planted, totals = Counter(), Counter()
    with db.mssql() as connection:
        target = connection.cursor()
        target.execute((ROOT / "schema.sql").read_text(encoding="utf-8"))
        for source, (connect, prefix, date_format) in SOURCES.items():
            loans, repayments, errors = make_branch(prefix, date_format, run_date)
            planted += errors
            old = connect()
            fill_source(old, loans, repayments)
            raw_loans, raw_repayments = read_source(old)
            old.close()
            totals += load(target, source, "loans", raw_loans, clean_loan, date_format)
            totals += load(target, source, "repayments", raw_repayments, clean_repayment, date_format)

        lost = query(target, ROOT / "reconcile.sql")
        if lost:
            sys.exit(f"Rows went missing in the migration: {lost}")
        connection.commit()

        found = Counter(duplicates=totals["duplicates"], rejected=totals["rejected"])
        for check in sorted((ROOT / "checks").glob("*.sql")):
            found[check.stem] = len(query(target, check))

    lines, names = write_report(folder, run_date, totals, planted, found)
    print("\n".join(lines))
    missed = [n for n in names if planted[n] != found[n]]
    if missed:
        sys.exit(f"Checks did not match the planted errors: {missed}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today(), help="YYYY-MM-DD")
    main(parser.parse_args().date)
