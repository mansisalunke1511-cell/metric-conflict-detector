# Active customers

**Official definition:** The number of real people who placed at least one order in the month, not counting canceled or unavailable orders.

**Rules:**
- Count: unique people using `customer_unique_id` (never `customer_id`, which changes with every order)
- Table: orders, joined to customers
- Include: all statuses except canceled and unavailable
- Exclude: `canceled`, `unavailable`
- Month based on: `order_purchase_timestamp`
- Unique: each person is counted once per month

**Owner:** Sales team
**Last updated:** 2026-12
