# Average order value

**Official definition:** Revenue divided by the number of orders, for delivered orders, per purchase month.

**Rules:**
- Calculate: SUM(`price`) divided by the number of unique `order_id`s (an average per order, not per item or per payment)
- Table: order_items, joined to orders
- Include: orders with status `delivered`
- Exclude: every other status; shipping (`freight_value`) is not included
- Month based on: `order_purchase_timestamp`
- Unique: divide by unique orders

**Owner:** Finance team
**Last updated:** 2026-12
