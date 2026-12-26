"""Ask the AI to read one SQL query and describe what it calculates."""
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai

project = Path(__file__).parent.parent
load_dotenv(project / ".env")
client = genai.Client()

# The query we want the AI to read
sql = (project / "queries" / "sales" / "revenue.sql").read_text()

prompt = f"""You are a data analyst. Read this SQL query and describe exactly how it calculates its metric.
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

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config={"response_mime_type": "application/json"},  # forces a JSON answer
)

definition = json.loads(response.text)        # turn the answer into a Python dictionary
print(json.dumps(definition, indent=2))       # print it nicely