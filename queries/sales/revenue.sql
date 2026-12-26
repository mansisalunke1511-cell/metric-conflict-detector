-- metric: revenue
-- team: sales
-- description: Monthly revenue
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(SUM(i.price + i.freight_value), 2) AS revenue
FROM order_items i
JOIN orders o ON o.order_id = i.order_id
GROUP BY month
ORDER BY month;
