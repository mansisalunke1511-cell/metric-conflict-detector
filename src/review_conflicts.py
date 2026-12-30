"""Second AI check: verify each conflict explanation before it goes into the report."""
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors

project = Path(__file__).parent.parent
load_dotenv(project / ".env")
client = genai.Client()

MODEL = "gemini-3.5-flash-lite"

PROMPT = """You are a careful reviewer checking another analyst's work.
The analyst said this team query does not match the official definition.
Check their explanation against the SQL, the official definition and the measured numbers.

Approve it only if:
1. Every difference it describes is really in the SQL
2. It does not miss an important difference
3. The direction of the gap makes sense (for example, counting extra orders should make a number higher)

Answer ONLY with JSON using these keys:
- approved: true or false
- issues: list of short sentences describing any problems (empty list if approved)
- final_explanation: the analyst's explanation if it is correct, or a corrected one-sentence explanation
- confidence: "high", "medium" or "low"

OFFICIAL DEFINITION:
{wiki}

TEAM QUERY:
{sql}

ANALYST'S EXPLANATION:
{explanation}

MEASURED NUMBERS FOR {month}:
Team value: {team_value}
Official value: {official_value}
Gap: {gap_pct}%
"""


def ask_ai(prompt):
    """Send a prompt to the AI and return its JSON answer. Retries if the AI is busy."""
    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            return json.loads(response.text)
        except errors.APIError as error:
            print(f"   AI busy or limited ({error.code}), retrying in 30 seconds...")
            time.sleep(30)
    raise RuntimeError("The AI is still unavailable after 5 tries. Please try again later.")


gaps = json.loads((project / "output" / "gaps.json").read_text())

reviews = []
for g in gaps:
    sql = (project / "queries" / g["file"]).read_text()
    wiki = (project / "wiki" / f"{g['metric']}.md").read_text()

    result = ask_ai(PROMPT.format(
        wiki=wiki, sql=sql, explanation=g["explanation"], month=g["month"],
        team_value=g["team_value"], official_value=g["official_value"], gap_pct=g["gap_pct"],
    ))
    result["file"] = g["file"]
    result["needs_human"] = (not result["approved"]) or result["confidence"] == "low"
    reviews.append(result)

    label = "NEEDS HUMAN" if result["needs_human"] else "APPROVED"
    print(f"{label:12} {g['file']} (confidence: {result['confidence']})")
    for issue in result["issues"]:
        print(f"             - {issue}")

    time.sleep(5)  # stay under the free-tier limit

(project / "output" / "reviews.json").write_text(json.dumps(reviews, indent=2))
approved = sum(1 for r in reviews if not r["needs_human"])
print(f"\nDone! {approved} of {len(reviews)} explanations approved, "
      f"{len(reviews) - approved} need a human.")