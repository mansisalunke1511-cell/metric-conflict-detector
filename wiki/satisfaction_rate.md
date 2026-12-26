# Satisfaction rate

**Official definition:** The percent of reviews with a score of 4 or 5.

**Rules:**
- Calculate: reviews with `review_score` >= 4, divided by all reviews, times 100
- Table: order_reviews, joined to orders
- Include: all reviews
- Satisfied means: a score of 4 or 5 (not only 5)
- Month based on: `order_purchase_timestamp` of the reviewed order
- Unique: each review is counted once

**Owner:** Support team
**Last updated:** 2026-12
