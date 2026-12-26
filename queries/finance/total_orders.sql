-- metric: total_orders
-- team: finance
-- description: Number of orders per month
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(*) AS total_orders
FROM orders
WHERE order_status NOT IN ('canceled', 'unavailable')
GROUP BY month
ORDER BY month;
