# Metric Conflict Detector

An automated AI workflow that finds when different teams calculate the same business metric in different ways, explains why the numbers differ, measures the gap, and produces a monthly report people can trust.

## The problem
In most companies, teams like Sales, Finance and Marketing each write their own SQL for metrics like "revenue." The numbers don't match, leadership gets several versions of the truth, and analysts spend days finding out why. As more companies let AI answer questions from their data, these hidden inconsistencies turn into confident wrong answers.

## How it works
1. **Collect:** reads every team's SQL query and the official metric definitions (a metrics wiki)
2. **Check data quality:** flags missing values, duplicates, impossible values and stale data
3. **Detect conflicts:** an LLM compares each query with the official definition
4. **Measure gaps:** runs each conflicting query and the official version on real data
5. **Review:** a second LLM checks every explanation against the SQL and the numbers; anything uncertain goes to a human
6. **Report and alert:** builds a monthly report (worst problems first) and sends a Slack alert
7. **Automate:** GitHub Actions runs the checks on every SQL change and every night

## Results
Tested on a demo company built from the real Olist e-commerce dataset: 25 SQL queries from 5 teams covering 9 metrics, with 15 planted conflicts.

| What was measured | Result |
|---|---|
| Planted conflicts caught | **14 of 15** (93% recall) |
| False alarms | **0** (100% precision) |
| AI reviewer test | Caught a deliberately wrong explanation and named the real cause |
| Real data issues found | 4 (for example, 814 duplicate review IDs) |
| Biggest revenue conflict | Sales and Marketing overstate May 2018 revenue by about **18%** |

The one missed conflict compares full timestamps instead of calendar days, a subtle difference that the small free model did not catch.

## Example from the report
> **Revenue: Marketing team (+18.0%, High)**
> Marketing says: 1,153,982.15 / Official: 977,544.69
> **Why:** The team query uses total payment values instead of product prices from delivered order items, and is missing the required order status filter.
> **Review:** Approved by AI reviewer

## MCP server
The project also runs as an MCP server, so AI assistants can use it as a set of tools:
- `list_metrics`, `get_definition`, `get_metric_value`, `list_conflicts`
- `run_sql`, with a guardrail that only allows read-only SELECT queries (tested: it blocks `DELETE`)

## Tech
Python, pandas, MySQL, SQLAlchemy, Google Gemini API, MCP (Model Context Protocol), GitHub Actions, Slack webhooks

## Project structure

```
queries/     team SQL queries (5 teams, 9 metrics)
wiki/        official metric definitions
src/         pipeline scripts and MCP server
tests/       answer sheet for evaluation
output/      results and monthly report
ci_data/     compressed data used by the automation
.github/     GitHub Actions workflows
```

## How to run it
1. Start MySQL (Docker) and load the data: `python src/load_data.py`
2. Add `GEMINI_API_KEY` (and optionally `SLACK_WEBHOOK_URL`) to a `.env` file
3. Run the pipeline, one step at a time:

```
python src/data_quality.py        # 1. check data quality
python src/check_conflicts.py     # 2. find conflicts with AI
python src/score.py               # 3. score against the answer sheet
python src/measure_gaps.py        # 4. measure the gaps
python src/review_conflicts.py    # 5. AI reviews the explanations
python src/build_report.py        # 6. build the monthly report
python src/send_alert.py          # 7. send the Slack alert
```

To try the MCP server: `python src/test_mcp.py`

## Next steps
- A Streamlit dashboard for browsing conflicts
- Comparing models (small vs. larger LLMs) on the same test set
- A pull request bot that comments on conflicting SQL

Data: Olist Brazilian E-Commerce Public Dataset (Kaggle), CC BY-NC-SA 4.0.