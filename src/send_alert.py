"""Send Slack and email alerts for high-severity metric conflicts."""
import json
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
import requests
from dotenv import load_dotenv

project = Path(__file__).parent.parent
load_dotenv(project / ".env")

gaps = json.loads((project / "output" / "gaps.json").read_text())
high = sorted([g for g in gaps if abs(g["gap_pct"]) >= 10],
              key=lambda g: abs(g["gap_pct"]), reverse=True)

# ---------- Build the message ----------
if not high:
    message = "All clear: no high-severity metric conflicts this month."
else:
    lines = [f":warning: *{len(high)} high-severity metric conflicts found*"]
    for g in high:
        team = g["file"].split("/")[0].capitalize()
        metric = g["metric"].replace("_", " ")
        lines.append(f"• *{metric}* ({team} team): {g['gap_pct']:+.1f}% vs official")
    lines.append("Full details are in the monthly report.")
    message = "\n".join(lines)

# ---------- Slack ----------
webhook = os.getenv("SLACK_WEBHOOK_URL")
if webhook:
    response = requests.post(webhook, json={"text": message}, timeout=10)
    print("Slack alert sent!" if response.ok else f"Slack error: {response.status_code}")
else:
    print("No Slack webhook found, skipping Slack.")

# ---------- Email ----------
email_from = os.getenv("EMAIL_ADDRESS")
email_password = os.getenv("EMAIL_APP_PASSWORD")
email_to = os.getenv("EMAIL_TO") or email_from

if email_from and email_password:
    email = EmailMessage()
    email["Subject"] = (f"Metric Conflict Detector: {len(high)} high-severity conflicts"
                        if high else "Metric Conflict Detector: all clear")
    email["From"] = email_from
    email["To"] = email_to
    email.set_content(message.replace("*", "").replace(":warning:", "WARNING:"))

    # Attach the latest monthly report, if there is one
    reports = sorted((project / "output").glob("report_*.md"))
    if reports:
        email.add_attachment(reports[-1].read_bytes(), maintype="text",
                             subtype="markdown", filename=reports[-1].name)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(email_from, email_password)
        server.send_message(email)
    print(f"Email sent to {email_to}!")
else:
    print("No email settings found, skipping email.")


# ---------- Save the alert for a GitHub issue ----------
alert_file = project / "output" / "alert.md"
if high:
    alert_file.write_text(message.replace("*", "**").replace(":warning:", "⚠️")
                          + "\n\n@mansisalunke1511-cell", encoding="utf-8")
elif alert_file.exists():
    alert_file.unlink()