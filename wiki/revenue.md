# Revenue

**Official definition:** The total product price of delivered orders, counted in the month the order was purchased.

**Rules:**
- Add: `price` from `order_items` (do not add shipping / `freight_value`)
- Table: order_items, joined to orders
- Include: orders with status `delivered`
- Exclude: every other status (canceled, unavailable, shipped, processing, and so on)
- Month based on: `order_purchase_timestamp`
- Unique: each item's price is added once

**Owner:** Finance team
**Last updated:** 2026-12
