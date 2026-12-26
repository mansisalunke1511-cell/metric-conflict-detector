-- metric: average_order_value
-- team: marketing
-- description: Average value of an order per month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(AVG(p.payment_value), 2) AS average_order_value
FROM order_payments p
JOIN orders o ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
ORDER BY month;
