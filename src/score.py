"""Compare the tool's findings with the secret answer sheet."""
import json
from pathlib import Path

project = Path(__file__).parent.parent

# What the tool found: True = conflict
results = json.loads((project / "output" / "conflicts.json").read_text())
found = {r["file"]: not r["matches_official"] for r in results}

# What we planted: read the table rows from the answer sheet
expected = {}
for line in (project / "tests" / "answer_sheet.md").read_text().splitlines():
    cells = [c.strip() for c in line.split("|")]
    if len(cells) > 4 and cells[2].endswith(".sql"):
        expected[cells[2]] = cells[3] == "YES"

caught = [f for f in expected if expected[f] and found.get(f)]
missed = [f for f in expected if expected[f] and not found.get(f)]
false_alarms = [f for f in expected if not expected[f] and found.get(f)]

print(f"Caught {len(caught)} of {sum(expected.values())} planted conflicts")
print(f"False alarms: {len(false_alarms)}")
for f in missed:
    print("  MISSED:", f)
for f in false_alarms:
    print("  FALSE ALARM:", f)