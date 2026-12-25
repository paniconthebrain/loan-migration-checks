-- Repayments that point to a loan that does not exist.
SELECT r.receipt_no, r.loan_no, r.amount
FROM repayments r
LEFT JOIN loans l ON l.loan_no = r.loan_no
WHERE l.loan_no IS NULL
ORDER BY r.receipt_no;
