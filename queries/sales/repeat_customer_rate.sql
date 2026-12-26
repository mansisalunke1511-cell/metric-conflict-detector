-- metric: repeat_customer_rate
-- team: sales
-- description: Percent of customers who ordered more than once
SELECT
    ROUND(100 * AVG(order_count > 1), 2) AS repeat_customer_rate
FROM (
    SELECT c.customer_unique_id, COUNT(*) AS order_count
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY c.customer_unique_id
) AS per_customer;
