# Cancellation rate

**Official definition:** The percent of orders that ended up canceled or unavailable.

**Rules:**
- Calculate: orders with status `canceled` or `unavailable`, divided by all orders, times 100
- Table: orders
- Include in the top number: `canceled` and `unavailable` (both count as cancellations)
- Include in the bottom number: all orders
- Month based on: `order_purchase_timestamp`
- Unique: each order is counted once

**Owner:** Operations team
**Last updated:** 2026-12
