-- metric: total_orders
-- team: operations
-- description: Number of orders per month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(i.order_id) AS total_orders
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY month
ORDER BY month;
