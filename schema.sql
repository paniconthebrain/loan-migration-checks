DROP TABLE IF EXISTS loans, repayments, rejected_rows, load_log;

CREATE TABLE loans (
    loan_no      VARCHAR(20)    NOT NULL PRIMARY KEY,
    source       VARCHAR(20)    NOT NULL,
    member_name  NVARCHAR(100)  NULL,
    disbursed_on DATE           NOT NULL,
    principal    DECIMAL(14, 2) NOT NULL,
    balance      DECIMAL(14, 2) NOT NULL
);

-- No foreign key to loans on purpose: orphans must load so a check can report them.
CREATE TABLE repayments (
    receipt_no VARCHAR(20)    NOT NULL PRIMARY KEY,
    source     VARCHAR(20)    NOT NULL,
    loan_no    VARCHAR(20)    NOT NULL,
    paid_on    DATE           NOT NULL,
    amount     DECIMAL(14, 2) NOT NULL
);

CREATE TABLE rejected_rows (
    source     VARCHAR(20)   NOT NULL,
    table_name VARCHAR(20)   NOT NULL,
    row_key    VARCHAR(20)   NOT NULL,
    reason     NVARCHAR(200) NOT NULL
);

CREATE TABLE load_log (
    source     VARCHAR(20) NOT NULL,
    table_name VARCHAR(20) NOT NULL,
    rows_read  INT NOT NULL,
    duplicates INT NOT NULL,
    rejected   INT NOT NULL
);
