-- Repayments dated before the loan was given out.
SELECT r.receipt_no, r.loan_no, r.paid_on, l.disbursed_on
FROM repayments r
JOIN loans l ON l.loan_no = r.loan_no
WHERE r.paid_on < l.disbursed_on
ORDER BY r.receipt_no;
