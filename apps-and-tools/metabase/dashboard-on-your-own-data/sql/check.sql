\connect kettle_ridge
\echo K1 360
SELECT count(*) FROM returns;
\echo K2 defective 118
SELECT reason, count(*) FROM returns GROUP BY reason ORDER BY 2 DESC LIMIT 1;
\echo K3 9.0
SELECT round(100.0 * count(r.return_id) / sum(oi.quantity), 1) FROM order_items oi JOIN products p ON p.product_id = oi.product_id LEFT JOIN returns r ON r.order_item_id = oi.order_item_id WHERE p.sku = 'EMBER-2';
\echo K4 104
SELECT count(*) FROM returns WHERE return_date BETWEEN DATE '2026-11-01' AND DATE '2026-11-30';
\echo K5 44
SELECT count(*) FROM returns r JOIN orders o ON o.order_id = r.order_id JOIN products p ON p.product_id = r.product_id WHERE p.sku = 'EMBER-2' AND r.reason = 'defective' AND o.warehouse = 'DC-West' AND r.return_date BETWEEN DATE '2026-11-01' AND DATE '2026-11-30';
\echo K6 9
SELECT count(*) FROM (SELECT o.customer_id FROM returns r JOIN orders o ON o.order_id = r.order_id GROUP BY o.customer_id HAVING count(*) >= 2) t;
\echo K7 213 K8 42737.00
SELECT count(*), sum(refund_usd) FROM returns WHERE return_date BETWEEN DATE '2026-09-01' AND DATE '2026-11-30';
\echo extra: row counts 12 2400 6900 8900 360
SELECT (SELECT count(*) FROM products),(SELECT count(*) FROM customers),(SELECT count(*) FROM orders),(SELECT count(*) FROM order_items),(SELECT count(*) FROM returns);
\echo extra: day gap min max (2,25), returns on 11/12 (0), refund mismatch (0), repeat max (2)
SELECT min(r.return_date-o.order_date), max(r.return_date-o.order_date) FROM returns r JOIN orders o USING (order_id);
SELECT count(*) FROM returns WHERE product_id IN (11,12);
SELECT count(*) FROM returns r JOIN order_items oi USING (order_item_id) WHERE r.refund_usd<>oi.unit_price_usd OR r.product_id<>oi.product_id OR r.order_id<>oi.order_id;
SELECT max(c) FROM (SELECT o.customer_id, count(*) c FROM returns r JOIN orders o USING (order_id) GROUP BY 1) t;
\echo extra: teaching mistake, returns whose ORDER date is Sep 1 to Nov 30
SELECT count(*), sum(r.refund_usd) FROM returns r JOIN orders o USING (order_id) WHERE o.order_date BETWEEN DATE '2026-09-01' AND DATE '2026-11-30';
\echo extra: by product x month, reason
SELECT p.product_name, to_char(return_date,'Mon') m, count(*) FROM returns r JOIN products p USING (product_id) GROUP BY 1,2,date_trunc('month',return_date) ORDER BY 1,date_trunc('month',return_date);
SELECT reason, count(*) FROM returns GROUP BY 1 ORDER BY 2 DESC;
