-- metric: active_customers
-- team: marketing
-- description: Customers who ordered in the month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT o.customer_id) AS active_customers
FROM orders o
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY month
ORDER BY month;
