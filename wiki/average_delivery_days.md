# Average delivery days

**Official definition:** The average number of days from purchase to the customer receiving the order, for delivered orders.

**Rules:**
- Calculate: average of DATEDIFF(`order_delivered_customer_date`, `order_purchase_timestamp`)
- Table: orders
- Include: orders with status `delivered` that have a delivery date
- Exclude: undelivered orders
- Start counting from: the purchase date (not the approval date)
- Month based on: `order_purchase_timestamp`
- Unique: each order is counted once

**Owner:** Operations team
**Last updated:** 2026-12
