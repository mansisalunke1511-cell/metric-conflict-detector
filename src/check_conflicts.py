"""Compare every team query with its official wiki definition."""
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

PROMPT = """You are a data quality reviewer.
Compare this team's SQL query with the official metric definition.
Check each rule: what is added or counted, which table, which records are included or excluded,
which date decides the month, and whether it counts unique things.
Two queries written differently can still match if they give the same result.

Answer ONLY with JSON using these keys:
- matches_official: true or false
- differences: list of short sentences, one per rule that differs (empty list if it matches)
- explanation: one plain-English sentence a manager could understand

OFFICIAL DEFINITION:
{wiki}

TEAM QUERY:
{sql}
"""


def check_query(sql, wiki):
    """Ask the AI whether one query matches the official definition. Retries if the AI is busy."""
    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=PROMPT.format(wiki=wiki, sql=sql),
                config={"response_mime_type": "application/json"},
            )
            return json.loads(response.text)
        except errors.APIError as error:
            print(f"   AI busy or limited ({error.code}), retrying in 30 seconds...")
            time.sleep(30)
    raise RuntimeError("The AI is still unavailable after 5 tries. Please try again later.")


results = []
for sql_file in sorted((project / "queries").glob("*/*.sql")):
    team = sql_file.parent.name
    metric = sql_file.stem                       # revenue.sql -> revenue
    wiki = (project / "wiki" / f"{metric}.md").read_text()

    result = check_query(sql_file.read_text(), wiki)
    result["file"] = f"{team}/{sql_file.name}"
    result["metric"] = metric
    results.append(result)

    if result["matches_official"]:
        print(f"OK        {result['file']}")
    else:
        print(f"CONFLICT  {result['file']}: {result['explanation']}")

    time.sleep(5)  # stay under the free-tier limit

(project / "output" / "conflicts.json").write_text(json.dumps(results, indent=2))
conflicts = sum(1 for r in results if not r["matches_official"])
print(f"\nDone! Found {conflicts} conflicts in {len(results)} queries.")