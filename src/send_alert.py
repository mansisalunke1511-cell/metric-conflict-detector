"""Send a Slack alert for high-severity metric conflicts."""
import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

project = Path(__file__).parent.parent
load_dotenv(project / ".env")
WEBHOOK = os.getenv("SLACK_WEBHOOK_URL")

gaps = json.loads((project / "output" / "gaps.json").read_text())
high = [g for g in gaps if abs(g["gap_pct"]) >= 10]   # High severity = 10% or more

if not high:
    message = "All clear: no high-severity metric conflicts this month."
else:
    lines = [f":warning: *{len(high)} high-severity metric conflicts found*"]
    for g in sorted(high, key=lambda g: abs(g["gap_pct"]), reverse=True):
        team = g["file"].split("/")[0].capitalize()
        metric = g["metric"].replace("_", " ")
        lines.append(f"• *{metric}* ({team} team): {g['gap_pct']:+.1f}% vs official")
    lines.append("Full details are in the monthly report.")
    message = "\n".join(lines)

if not WEBHOOK:
    print("No SLACK_WEBHOOK_URL found, so here is the message instead:\n")
    print(message)
else:
    response = requests.post(WEBHOOK, json={"text": message}, timeout=10)
    if response.ok:
        print("Alert sent to Slack!")
    else:
        print(f"Slack error: {response.status_code} {response.text}")