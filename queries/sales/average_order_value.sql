-- metric: average_order_value
-- team: sales
-- description: Average value of an order per month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(AVG(i.price), 2) AS average_order_value
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;
