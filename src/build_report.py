"""Build the monthly metrics report from the saved results."""
import json
from datetime import date
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

project = Path(__file__).parent.parent
engine = create_engine("mysql+pymysql://root:olistpass@127.0.0.1:3308/olist_store")
REPORT_MONTH = "2018-05"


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


def severity(gap_pct):
    """Turn a percent gap into High / Medium / Low."""
    size = abs(gap_pct)
    if size >= 10:
        return "High"
    if size >= 2:
        return "Medium"
    return "Low"


def pretty(metric):
    """revenue_total -> Revenue total"""
    return metric.replace("_", " ").capitalize()


conflicts = json.loads((project / "output" / "conflicts.json").read_text())
gaps = json.loads((project / "output" / "gaps.json").read_text())
reviews = {r["file"]: r for r in json.loads((project / "output" / "reviews.json").read_text())}
# Official query for each metric = one the tool said matches the wiki
official = {}
for r in conflicts:
    if r["matches_official"] and r["metric"] not in official:
        official[r["metric"]] = r["file"]

status = "Needs approval (conflicts found)" if gaps else "All clear"
lines = [
    f"# Monthly Metrics Report: {REPORT_MONTH}",
    "",
    f"**Status:** {status}  ",
    f"**Generated on:** {date.today()}",
    "",
    "## Summary",
    f"- {len(official)} metrics with an official number",
    f"- {len(conflicts)} team queries reviewed",
    f"- {len(gaps)} conflicts measured",
    "",
    "## This month's official numbers",
    "",
    "| Metric | Value | Source |",
    "|---|---|---|",
]
for metric, file in sorted(official.items()):
    value = value_for_month(run_query(file))
    shown = "no data" if value is None else f"{value:,.2f}"
    lines.append(f"| {pretty(metric)} | {shown} | {file} |")

lines += ["", "## Conflicts found (worst first)", ""]
for i, g in enumerate(sorted(gaps, key=lambda g: abs(g["gap_pct"]), reverse=True), start=1):
    team = g["file"].split("/")[0].capitalize()
    lines += [
        f"### {i}. {pretty(g['metric'])}: {team} team ({g['gap_pct']:+.1f}%, {severity(g['gap_pct'])})",
        f"- {team} says: {g['team_value']:,.2f} / Official: {g['official_value']:,.2f}",
                f"- **Why:** {reviews[g['file']]['final_explanation'] if g['file'] in reviews else g['explanation']}",
        f"- **Review:** {'Needs human review' if reviews.get(g['file'], {}).get('needs_human') else 'Approved by AI reviewer'}",
        "",
    ]

# Count conflicts per team
counts = {}
for g in gaps:
    team = g["file"].split("/")[0].capitalize()
    counts[team] = counts.get(team, 0) + 1

lines += ["## Open conflicts by team", "", "| Team | Conflicts |", "|---|---|"]
for team, n in sorted(counts.items(), key=lambda x: -x[1]):
    lines.append(f"| {team} | {n} |")



# Data quality section
quality = json.loads((project / "output" / "data_quality.json").read_text())
s = quality["summary"]
lines += ["", "## Data quality", "",
          f"{s['PASS']} checks passed, {s['WARN']} warnings, {s['FAIL']} failures. "
          f"Latest order in the data: {quality['latest_order']}.", "",
          "| Status | Table | Check | Problem rows |", "|---|---|---|---|"]
for c in quality["checks"]:
    if c["status"] != "PASS":
        lines.append(f"| {c['status']} | {c['table']} | {c['check']} | {c['problems']:,} ({c['pct']}%) |")

report_file = project / "output" / f"report_{REPORT_MONTH}.md"
report_file.write_text("\n".join(lines), encoding="utf-8")
print(f"Report saved to {report_file}")