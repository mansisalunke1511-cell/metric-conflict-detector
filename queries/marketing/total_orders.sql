-- metric: total_orders
-- team: marketing
-- description: Number of orders per month
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT order_id) AS total_orders
FROM orders
WHERE order_status <> 'canceled'
  AND order_status <> 'unavailable'
GROUP BY month
ORDER BY month;
