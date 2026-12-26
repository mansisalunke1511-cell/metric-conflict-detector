-- metric: on_time_delivery_rate
-- team: sales
-- description: Percent of orders delivered on time, per month
SELECT
    DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(100 * SUM(order_delivered_customer_date <= order_estimated_delivery_date)
          / COUNT(*), 2) AS on_time_delivery_rate
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
GROUP BY month
ORDER BY month;
