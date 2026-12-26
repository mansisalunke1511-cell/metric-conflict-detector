# Repeat customer rate

**Official definition:** The percent of real people who placed more than one order, across all time.

**Rules:**
- Calculate: people with more than one order, divided by all people with at least one order, times 100
- Count people with: `customer_unique_id` (never `customer_id`, which changes with every order)
- Table: orders, joined to customers
- Include: all statuses except canceled and unavailable
- Exclude: `canceled`, `unavailable`
- Time period: all time (not per month)
- Unique: each person is counted once

**Owner:** Sales team
**Last updated:** 2026-12
