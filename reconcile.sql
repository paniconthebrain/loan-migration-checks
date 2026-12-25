-- Every row read must be loaded, dropped as a duplicate, or rejected.
-- This returns a row only when some are unaccounted for.
WITH loaded AS (
    SELECT source, 'loans' AS table_name, COUNT(*) AS n FROM loans GROUP BY source
    UNION ALL
    SELECT source, 'repayments', COUNT(*) FROM repayments GROUP BY source
)
SELECT g.source, g.table_name, g.rows_read, COALESCE(l.n, 0) AS loaded, g.duplicates, g.rejected
FROM load_log g
LEFT JOIN loaded l ON l.source = g.source AND l.table_name = g.table_name
WHERE g.rows_read <> COALESCE(l.n, 0) + g.duplicates + g.rejected;
