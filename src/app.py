"""Streamlit dashboard for the Metric Conflict Detector."""
import json
import os
import time
from pathlib import Path
import pandas as pd
import requests
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import errors

project = Path(__file__).parent.parent
output = project / "output"
load_dotenv(project / ".env")

st.set_page_config(page_title="Metric Conflict Detector", page_icon="📊", layout="wide")

MODEL = "gemini-3.5-flash-lite"

CHECK_PROMPT = """You are a data quality reviewer.
Compare this SQL query with the official metric definition.
Check each rule: what is added or counted, which table, which records are included or excluded,
which date decides the month, and whether it counts unique things.
Two queries written differently can still match if they give the same result.

Answer ONLY with JSON using these keys:
- matches_official: true or false
- differences: list of short sentences, one per rule that differs (empty list if it matches)
- explanation: one plain-English sentence a manager could understand

OFFICIAL DEFINITION:
{wiki}

SQL QUERY:
{sql}
"""


@st.cache_data
def load(name):
    """Read one of the tool's saved result files."""
    return json.loads((output / name).read_text())


def severity(gap_pct):
    size = abs(gap_pct)
    return "High" if size >= 10 else ("Medium" if size >= 2 else "Low")


def check_query(sql, wiki):
    """Ask the AI whether a query matches the official definition (with retries)."""
    client = genai.Client()
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=CHECK_PROMPT.format(wiki=wiki, sql=sql),
                config={"response_mime_type": "application/json"},
            )
            return json.loads(response.text)
        except errors.APIError:
            time.sleep(10)
    return None


def alert_message(gaps):
    """Build the Slack message for high-severity conflicts."""
    high = gaps[gaps["severity"] == "High"]
    if high.empty:
        return "All clear: no high-severity metric conflicts this month."
    lines = [f":warning: *{len(high)} high-severity metric conflicts found*"]
    for _, g in high.iterrows():
        lines.append(f"• *{g['metric_name']}* ({g['team']} team): {g['gap_pct']:+.1f}% vs official")
    return "\n".join(lines)


def build_context():
    """Everything the bot is allowed to know: the latest report and the wiki."""
    reports = sorted(output.glob("report_*.md"))
    report = reports[-1].read_text(encoding="utf-8") if reports else "No report yet."
    wiki = "\n\n".join(p.read_text() for p in sorted((project / "wiki").glob("*.md")))
    return f"""You are the assistant for the Metric Conflict Detector dashboard.
Answer ONLY using the information below. If the answer is not in it, say you don't know.
Keep answers short and clear. Mention the team, the metric and the numbers when relevant.

MONTHLY REPORT:
{report}

OFFICIAL METRIC DEFINITIONS:
{wiki}
"""


def ask_bot(messages):
    """Send the whole conversation to the AI and return its answer (with retries)."""
    client = genai.Client()
    contents = [{"role": "user" if m["role"] == "user" else "model",
                 "parts": [{"text": m["content"]}]} for m in messages]
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config={"system_instruction": build_context()},
            )
            return response.text
        except errors.APIError:
            time.sleep(10)
    return "Sorry, the AI is busy right now. Please try again in a minute."


# ---------- Load the results ----------
conflicts = load("conflicts.json")
reviews = {r["file"]: r for r in load("reviews.json")}
quality = load("data_quality.json")

gaps = pd.DataFrame(load("gaps.json"))
gaps["team"] = gaps["file"].str.split("/").str[0].str.capitalize()
gaps["metric_name"] = gaps["metric"].str.replace("_", " ").str.capitalize()
gaps["severity"] = gaps["gap_pct"].apply(severity)
gaps["review"] = gaps["file"].map(
    lambda f: "Needs human" if reviews.get(f, {}).get("needs_human") else "Approved")
gaps["why"] = gaps["file"].map(
    lambda f: reviews.get(f, {}).get("final_explanation")).fillna(gaps["explanation"])
gaps["label"] = gaps["team"] + " / " + gaps["metric_name"]
gaps = gaps.sort_values("gap_pct", key=abs, ascending=False)

# Score against the answer sheet
expected = {}
for line in (project / "tests" / "answer_sheet.md").read_text().splitlines():
    cells = [c.strip() for c in line.split("|")]
    if len(cells) > 4 and cells[2].endswith(".sql"):
        expected[cells[2]] = cells[3] == "YES"
found = {r["file"]: not r["matches_official"] for r in conflicts}
caught = sum(1 for f, is_conflict in expected.items() if is_conflict and found.get(f))
false_alarms = sum(1 for f, is_conflict in expected.items() if not is_conflict and found.get(f))

# ---------- Page ----------
st.title("📊 Metric Conflict Detector")
st.caption("Finds when teams calculate the same metric differently, explains why, and measures the gap.")
last_run_file = output / "last_run.txt"
last_run = last_run_file.read_text().strip() if last_run_file.exists() else "not yet run by the automation"
st.caption(f"🕒 Results last updated: {last_run}")

tab_overview, tab_chat, tab_check, tab_conflicts, tab_gaps, tab_quality, tab_report = st.tabs(
    ["Overview", "💬 Ask the bot", "🔍 Check a query", "Conflicts", "Gaps", "Data quality", "Report"])

with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Queries reviewed", len(conflicts))
    c2.metric("Conflicts found", len(gaps))
    c3.metric("High severity", int((gaps["severity"] == "High").sum()))
    c4.metric("Data quality warnings", quality["summary"]["WARN"])
    st.success(f"Evaluation: caught {caught} of {sum(expected.values())} planted conflicts, "
               f"with {false_alarms} false alarms.")

    st.subheader("Worst conflicts")
    st.dataframe(gaps[["team", "metric_name", "gap_pct", "severity"]].head(5),
                 hide_index=True, use_container_width=True)

    b1, b2 = st.columns(2)
    if b1.button("📣 Send Slack alert"):
        webhook = os.getenv("SLACK_WEBHOOK_URL")
        if not webhook:
            st.warning("No SLACK_WEBHOOK_URL found. This is the message that would be sent:")
            st.code(alert_message(gaps))
        else:
            response = requests.post(webhook, json={"text": alert_message(gaps)}, timeout=10)
            if response.ok:
                st.success("Alert sent to Slack!")
            else:
                st.error(f"Slack error: {response.status_code}")
    if b2.button("🔄 Reload results"):
        st.cache_data.clear()
        st.rerun()

with tab_chat:
    st.write("Ask anything about the conflicts, the metrics or the data quality.")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    question = st.chat_input("e.g. Which team has the biggest revenue conflict?")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer = ask_bot(st.session_state.messages)
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

    if st.session_state.messages and st.button("🗑️ Clear chat"):
        st.session_state.messages = []
        st.rerun()

with tab_check:
    st.write("Paste any SQL query and pick the metric it is supposed to calculate. "
             "The AI checks it against the official definition.")
    metrics = sorted(p.stem for p in (project / "wiki").glob("*.md"))
    metric = st.selectbox("Metric", metrics, index=metrics.index("revenue"))
    example = (project / "queries" / "sales" / "revenue.sql").read_text()
    sql = st.text_area("SQL query", value=example, height=240)

    if st.button("Check this query", type="primary"):
        wiki = (project / "wiki" / f"{metric}.md").read_text()
        with st.spinner("The AI is checking your query..."):
            result = check_query(sql, wiki)
        if result is None:
            st.error("The AI is busy right now. Please try again in a minute.")
        elif result["matches_official"]:
            st.success("✅ This query matches the official definition.")
        else:
            st.error("⚠️ Conflict found")
            st.write(f"**Why:** {result['explanation']}")
            for difference in result["differences"]:
                st.write(f"- {difference}")
        with st.expander("Official definition"):
            st.markdown(wiki)

with tab_conflicts:
    teams = st.multiselect("Team", sorted(gaps["team"].unique()))
    levels = st.multiselect("Severity", ["High", "Medium", "Low"])
    shown = gaps
    if teams:
        shown = shown[shown["team"].isin(teams)]
    if levels:
        shown = shown[shown["severity"].isin(levels)]
    st.dataframe(shown[["team", "metric_name", "team_value", "official_value",
                        "gap_pct", "severity", "review"]],
                 hide_index=True, use_container_width=True)
    for _, row in shown.iterrows():
        with st.expander(f"{row['label']}  ({row['gap_pct']:+.1f}%, {row['severity']})"):
            st.write(f"**{row['team']} says:** {row['team_value']:,.2f}  |  "
                     f"**Official:** {row['official_value']:,.2f}")
            st.write(f"**Why:** {row['why']}")
            st.write(f"**Review:** {row['review']}")

with tab_gaps:
    st.write("How far each team's number is from the official one (percent).")
    st.bar_chart(gaps.set_index("label")["gap_pct"])

with tab_quality:
    s = quality["summary"]
    st.write(f"**{s['PASS']} passed, {s['WARN']} warnings, {s['FAIL']} failures.** "
             f"Latest order in the data: {quality['latest_order']}")
    st.dataframe(pd.DataFrame(quality["checks"]), hide_index=True, use_container_width=True)

with tab_report:
    reports = sorted(output.glob("report_*.md"))
    if reports:
        st.markdown(reports[-1].read_text(encoding="utf-8"))
    else:
        st.info("No report yet. Run src/build_report.py first.")