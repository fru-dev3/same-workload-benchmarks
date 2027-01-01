-- 1. All 11 weekly category summary rows
SELECT category, iso_year, iso_week, returns, units, refund_total
FROM refunds_by_category_week
ORDER BY category, iso_week;

-- 2. Totals per category
SELECT category, SUM(refund_total) AS category_total, SUM(returns) AS total_returns
FROM refunds_by_category_week
GROUP BY category
ORDER BY category;

-- 3. Overall check (expected: 11 rows, 3945.00 refunds, 14 returns, 16 units)
SELECT COUNT(*) AS row_count,
       SUM(refund_total) AS total_refunds,
       SUM(returns) AS total_returns,
       SUM(units) AS total_units
FROM refunds_by_category_week;
