-- metric: cancellation_rate
-- team: finance
-- description: Percent of orders canceled, per month
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(100 * AVG(order_status = 'canceled'), 2) AS cancellation_rate
FROM orders
GROUP BY month
ORDER BY month;
