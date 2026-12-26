-- metric: active_customers
-- team: finance
-- description: Customers who ordered in the month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    COUNT(DISTINCT c.customer_unique_id) AS active_customers
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;
