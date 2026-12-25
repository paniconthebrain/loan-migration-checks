-- The balance should equal the principal minus everything repaid.
SELECT l.loan_no,
       l.balance                                   AS stored_balance,
       l.principal - COALESCE(SUM(r.amount), 0)    AS expected_balance
FROM loans l
LEFT JOIN repayments r ON r.loan_no = l.loan_no
GROUP BY l.loan_no, l.balance, l.principal
HAVING l.balance <> l.principal - COALESCE(SUM(r.amount), 0)
ORDER BY l.loan_no;
