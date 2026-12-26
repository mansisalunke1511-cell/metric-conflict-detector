-- metric: repeat_customer_rate
-- team: marketing
-- description: Percent of customers who ordered more than once
SELECT
    ROUND(100 * AVG(order_count > 1), 2) AS repeat_customer_rate
FROM (
    SELECT o.customer_id, COUNT(*) AS order_count
    FROM orders o
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY o.customer_id
) AS per_customer;
