"""Check the store data for missing values, duplicates and impossible numbers."""
import json
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

project = Path(__file__).parent.parent
engine = create_engine("mysql+pymysql://root:olistpass@127.0.0.1:3308/olist_store")

# Each check: (table, what it checks, SQL that counts the problem rows)
CHECKS = [
    ("orders", "Missing purchase date",
     "SELECT SUM(order_purchase_timestamp IS NULL) FROM orders"),
    ("orders", "Delivered but no delivery date",
     "SELECT COUNT(*) FROM orders WHERE order_status = 'delivered' AND order_delivered_customer_date IS NULL"),
    ("orders", "Delivered before it was bought",
     "SELECT COUNT(*) FROM orders WHERE order_delivered_customer_date < order_purchase_timestamp"),
    ("orders", "Duplicate order IDs",
     "SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders"),
    ("orders", "Orders with no items",
     "SELECT COUNT(*) FROM orders o LEFT JOIN order_items i ON i.order_id = o.order_id WHERE i.order_id IS NULL"),
    ("order_items", "Zero or negative price",
     "SELECT COUNT(*) FROM order_items WHERE price <= 0"),
    ("order_items", "Duplicate item rows",
     "SELECT COUNT(*) - COUNT(DISTINCT order_id, order_item_id) FROM order_items"),
    ("order_payments", "Zero or negative payment",
     "SELECT COUNT(*) FROM order_payments WHERE payment_value <= 0"),
    ("order_reviews", "Score outside 1 to 5",
     "SELECT COUNT(*) FROM order_reviews WHERE review_score NOT BETWEEN 1 AND 5"),
    ("order_reviews", "Duplicate review IDs",
     "SELECT COUNT(*) - COUNT(DISTINCT review_id) FROM order_reviews"),
    ("customers", "Missing person ID",
     "SELECT SUM(customer_unique_id IS NULL) FROM customers"),
]


def number(sql):
    """Run a query that returns one number."""
    value = pd.read_sql(text(sql), engine).iloc[0, 0]
    return 0 if pd.isna(value) else int(value)


results = []
for table, check, sql in CHECKS:
    problems = number(sql)
    total = number(f"SELECT COUNT(*) FROM {table}")
    pct = 100 * problems / total if total else 0
    status = "PASS" if problems == 0 else ("WARN" if pct < 1 else "FAIL")

    results.append({"table": table, "check": check, "problems": problems,
                    "total_rows": total, "pct": round(pct, 2), "status": status})
    print(f"{status:5} {table:15} {check:32} {problems:>7,} rows ({pct:.2f}%)")

latest = pd.read_sql(text("SELECT MAX(order_purchase_timestamp) FROM orders"), engine).iloc[0, 0]
print(f"\nLatest order in the data: {latest}")

counts = {s: sum(1 for r in results if r["status"] == s) for s in ["PASS", "WARN", "FAIL"]}
print(f"Summary: {counts['PASS']} pass, {counts['WARN']} warn, {counts['FAIL']} fail")

output = {"latest_order": str(latest), "summary": counts, "checks": results}
(project / "output" / "data_quality.json").write_text(json.dumps(output, indent=2))
print("Saved to output/data_quality.json")