DROP TABLE IF EXISTS loans, repayments, rejected_rows, load_log;

CREATE TABLE loans (
    loan_no      TEXT PRIMARY KEY,
    source       TEXT NOT NULL,
    member_name  TEXT,
    disbursed_on DATE NOT NULL,
    principal    NUMERIC(14, 2) NOT NULL,
    balance      NUMERIC(14, 2) NOT NULL
);

-- No foreign key to loans on purpose: orphans must load so a check can report them.
CREATE TABLE repayments (
    receipt_no TEXT PRIMARY KEY,
    source     TEXT NOT NULL,
    loan_no    TEXT NOT NULL,
    paid_on    DATE NOT NULL,
    amount     NUMERIC(14, 2) NOT NULL
);

CREATE TABLE rejected_rows (
    source     TEXT NOT NULL,
    table_name TEXT NOT NULL,
    row_key    TEXT NOT NULL,
    reason     TEXT NOT NULL
);

CREATE TABLE load_log (
    source     TEXT NOT NULL,
    table_name TEXT NOT NULL,
    rows_read  INT  NOT NULL,
    duplicates INT  NOT NULL,
    rejected   INT  NOT NULL
);
