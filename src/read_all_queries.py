"""Ask the AI to describe every team query and save the results."""
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

project = Path(__file__).parent.parent
load_dotenv(project / ".env")
client = genai.Client()

PROMPT = """You are a data analyst. Read this SQL query and describe exactly how it calculates its metric.
Answer ONLY with JSON using these keys:
- metric_name: the metric this query calculates
- calculation: what is added, counted or averaged (for example SUM(price))
- tables: list of tables used
- included_records: which rows are kept or left out (status filters and so on)
- date_column: which date column decides the month, or null
- counts_unique: true if it counts unique things (DISTINCT), false otherwise
- summary: one plain-English sentence

SQL:
{sql}
"""


def describe_query(sql):
    """Send one SQL query to the AI and return its answer as a dictionary."""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=PROMPT.format(sql=sql),
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)


results = []
for sql_file in sorted((project / "queries").glob("*/*.sql")):
    team = sql_file.parent.name
    print(f"Reading {team}/{sql_file.name} ...")

    definition = describe_query(sql_file.read_text())
    definition["team"] = team
    definition["file"] = f"{team}/{sql_file.name}"
    results.append(definition)

    time.sleep(5)  # pause so we stay under the free-tier limit

output_folder = project / "output"
output_folder.mkdir(exist_ok=True)
(output_folder / "definitions.json").write_text(json.dumps(results, indent=2))
print(f"Done! Saved {len(results)} definitions to output/definitions.json")