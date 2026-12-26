# Total orders

**Official definition:** The number of orders placed in a month, not counting canceled or unavailable orders.

**Rules:**
- Count: orders (one per `order_id`, never one per item)
- Table: orders
- Include: all statuses except canceled and unavailable
- Exclude: `canceled`, `unavailable`
- Month based on: `order_purchase_timestamp`
- Unique: each order is counted once

**Owner:** Finance team
**Last updated:** 2026-12
