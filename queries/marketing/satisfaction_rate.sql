-- metric: satisfaction_rate
-- team: marketing
-- description: Percent of satisfied customers, per month
SELECT
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS month,
    ROUND(100 * AVG(r.review_score = 5), 2) AS satisfaction_rate
FROM order_reviews r
JOIN orders o ON o.order_id = r.order_id
GROUP BY month
ORDER BY month;
