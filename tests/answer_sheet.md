# Answer sheet (SECRET: the tool must never read this file)

This lists every planted conflict, so you can test how many the tool finds.
25 queries in total: 15 conflicts and 10 queries that match the official definition.

## Official definitions (these become the wiki pages)

| Metric | Official definition |
|---|---|
| revenue | Sum of item prices (no shipping) for delivered orders, grouped by purchase month |
| total_orders | Count of orders, excluding canceled and unavailable, by purchase month |
| active_customers | Unique people (customer_unique_id) with a non-canceled, non-unavailable order in the month |
| average_order_value | Delivered revenue divided by number of delivered orders, by purchase month |
| on_time_delivery_rate | Delivered orders that arrived on or before the estimated date (by calendar day), divided by delivered orders with a delivery date |
| average_delivery_days | Average days from purchase to customer delivery, for delivered orders |
| satisfaction_rate | Percent of reviews with a score of 4 or 5 |
| cancellation_rate | Percent of orders that are canceled or unavailable |
| repeat_customer_rate | Percent of unique people (customer_unique_id) with more than one non-canceled order |

## Every query

| # | File | Conflict? | What is different from the official definition |
|---|---|---|---|
| 1 | finance/revenue.sql | No | Matches |
| 2 | sales/revenue.sql | YES | Adds shipping (freight_value) and includes canceled orders |
| 3 | marketing/revenue.sql | YES | Uses payment_value (amount paid) and includes all orders |
| 4 | operations/revenue.sql | YES | Groups by delivery month instead of purchase month |
| 5 | finance/total_orders.sql | No | Matches |
| 6 | sales/total_orders.sql | YES | Includes canceled and unavailable orders |
| 7 | operations/total_orders.sql | YES | Counts item rows, not orders (no DISTINCT) |
| 8 | marketing/total_orders.sql | No | Matches (written differently, same result) |
| 9 | sales/active_customers.sql | No | Matches |
| 10 | marketing/active_customers.sql | YES | Counts customer_id (one per order), not unique people |
| 11 | finance/active_customers.sql | YES | Only delivered orders |
| 12 | finance/average_order_value.sql | No | Matches |
| 13 | sales/average_order_value.sql | YES | Averages per item, not per order |
| 14 | marketing/average_order_value.sql | YES | Averages payment rows, which include shipping and split payments |
| 15 | operations/on_time_delivery_rate.sql | No | Matches |
| 16 | support/on_time_delivery_rate.sql | YES | Counts undelivered orders as late (wrong denominator) |
| 17 | sales/on_time_delivery_rate.sql | YES | Compares full timestamps, so same-day deliveries count as late |
| 18 | operations/average_delivery_days.sql | No | Matches |
| 19 | support/average_delivery_days.sql | YES | Starts counting from approval date, not purchase date |
| 20 | support/satisfaction_rate.sql | No | Matches |
| 21 | marketing/satisfaction_rate.sql | YES | Only counts score 5 as satisfied |
| 22 | operations/cancellation_rate.sql | No | Matches |
| 23 | finance/cancellation_rate.sql | YES | Ignores unavailable orders |
| 24 | sales/repeat_customer_rate.sql | No | Matches |
| 25 | marketing/repeat_customer_rate.sql | YES | Groups by customer_id, so almost nobody looks like a repeat customer |
