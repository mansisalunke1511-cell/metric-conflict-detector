-- metric: revenue
-- team: operations
-- description: Monthly revenue
SELECT
    DATE_FORMAT(o.order_delivered_customer_date, '%Y-%m') AS month,
    ROUND(SUM(i.price), 2) AS revenue
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;
