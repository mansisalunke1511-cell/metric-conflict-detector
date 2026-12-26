-- metric: revenue
-- team: marketing
-- description: Monthly revenue
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(SUM(p.payment_value), 2) AS revenue
FROM order_payments p
JOIN orders o ON o.order_id = p.order_id
GROUP BY month
ORDER BY month;
