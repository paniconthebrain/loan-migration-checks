-- Loans with no member name.
SELECT loan_no, source
FROM loans
WHERE member_name IS NULL
ORDER BY loan_no;
