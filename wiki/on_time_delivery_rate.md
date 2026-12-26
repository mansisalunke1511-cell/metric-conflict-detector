# On-time delivery rate

**Official definition:** The percent of delivered orders that arrived on or before the promised date, comparing calendar days.

**Rules:**
- Calculate: delivered orders where DATE(`order_delivered_customer_date`) <= DATE(`order_estimated_delivery_date`), divided by all delivered orders that have a delivery date, times 100
- Table: orders
- Include: orders with status `delivered` that have a delivery date
- Exclude: undelivered orders (they are not counted as late)
- Compare: calendar days only, not full timestamps (a delivery later on the promised day is on time)
- Month based on: `order_purchase_timestamp`
- Unique: each order is counted once

**Owner:** Operations team
**Last updated:** 2026-12
