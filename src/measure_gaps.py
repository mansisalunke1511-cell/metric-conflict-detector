"""Run each conflicting query next to the official version and measure the gap."""
import json
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

project = Path(__file__).parent.parent
engine = create_engine("mysql+pymysql://root:olistpass@127.0.0.1:3308/olist_store")
REPORT_MONTH = "2018-05"   # the month we compare


def run_query(file):
    """Run one query file in MySQL and return the result as a table."""
    sql = (project / "queries" / file).read_text()
    return pd.read_sql(text(sql), engine)


def value_for_month(df):
    """Pick the number for REPORT_MONTH (or the single number if there is no month)."""
    if "month" in df.columns:
        row = df[df["month"] == REPORT_MONTH]
        return None if row.empty else float(row.iloc[0, 1])
    return float(df.iloc[0, 0])


results = json.loads((project / "output" / "conflicts.json").read_text())

# For each metric, use a query the tool said matches the wiki as the official version
official = {}
for r in results:
    if r["matches_official"] and r["metric"] not in official:
        official[r["metric"]] = r["file"]

gaps = []
for r in results:
    if r["matches_official"]:
        continue
    ref = official.get(r["metric"])
    if ref is None:
        print(f"SKIP  {r['file']}: no official query to compare with")
        continue

    team_value = value_for_month(run_query(r["file"]))
    official_value = value_for_month(run_query(ref))
    if team_value is None or official_value is None:
        print(f"SKIP  {r['file']}: no data for {REPORT_MONTH}")
        continue

    gap_pct = 100 * (team_value - official_value) / official_value
    print(f"{r['file']:40} {team_value:>14,.2f} vs official {official_value:>14,.2f}  ({gap_pct:+.1f}%)")
    gaps.append({
        "file": r["file"], "metric": r["metric"], "official_file": ref,
        "month": REPORT_MONTH, "team_value": team_value,
        "official_value": official_value, "gap_pct": round(gap_pct, 1),
        "explanation": r["explanation"],
    })

(project / "output" / "gaps.json").write_text(json.dumps(gaps, indent=2))
print(f"\nSaved {len(gaps)} measured gaps to output/gaps.json")