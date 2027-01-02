SELECT count(*) AS repeat_returners
FROM (
SELECT o.customer_id
FROM returns r
JOIN orders o ON o.order_id = r.order_id
GROUP BY o.customer_id
HAVING count(*) >= 2
) t
