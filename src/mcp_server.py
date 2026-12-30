"""MCP server: lets AI assistants use the Metric Conflict Detector as tools."""
import json
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text
from mcp.server.fastmcp import FastMCP

project = Path(__file__).parent.parent
engine = create_engine("mysql+pymysql://root:olistpass@127.0.0.1:3308/olist_store")
mcp = FastMCP("metric-conflict-detector")

BLOCKED_WORDS = ["insert", "update", "delete", "drop", "alter", "create", "truncate", "grant", "replace"]


def load(name):
    """Read one of the tool's saved result files."""
    return json.loads((project / "output" / name).read_text())


def official_queries():
    """For each metric, the query the tool found matches the wiki."""
    official = {}
    for r in load("conflicts.json"):
        if r["matches_official"] and r["metric"] not in official:
            official[r["metric"]] = r["file"]
    return official


@mcp.tool()
def list_metrics() -> list[str]:
    """List every metric that has an official definition."""
    return sorted(p.stem for p in (project / "wiki").glob("*.md"))


@mcp.tool()
def get_definition(metric: str) -> str:
    """Return the official definition of a metric, such as 'revenue'."""
    page = project / "wiki" / f"{metric}.md"
    if not page.exists():
        return f"No official definition for '{metric}'. Use list_metrics to see options."
    return page.read_text()


@mcp.tool()
def get_metric_value(metric: str, month: str) -> dict:
    """Return the official value of a metric for a month, written like '2018-05'."""
    file = official_queries().get(metric)
    if file is None:
        return {"error": f"No official query for '{metric}'."}
    df = pd.read_sql(text((project / "queries" / file).read_text()), engine)
    if "month" in df.columns:
        row = df[df["month"] == month]
        value = None if row.empty else float(row.iloc[0, 1])
    else:
        value = float(df.iloc[0, 0])
    return {"metric": metric, "month": month, "value": value, "source": file}


@mcp.tool()
def list_conflicts(min_gap_pct: float = 0) -> list[dict]:
    """List conflicts found, biggest first. Use min_gap_pct=10 for high-severity only."""
    reviews = {r["file"]: r for r in load("reviews.json")}
    results = []
    for g in sorted(load("gaps.json"), key=lambda g: abs(g["gap_pct"]), reverse=True):
        if abs(g["gap_pct"]) >= min_gap_pct:
            review = reviews.get(g["file"], {})
            results.append({
                "metric": g["metric"],
                "team": g["file"].split("/")[0],
                "gap_pct": g["gap_pct"],
                "explanation": review.get("final_explanation", g["explanation"]),
                "needs_human_review": review.get("needs_human", False),
            })
    return results


@mcp.tool()
def run_sql(query: str) -> list[dict]:
    """Run a read-only SELECT query on the store database. Returns at most 50 rows."""
    cleaned = query.strip().rstrip(";")
    words = cleaned.lower().split()
    if not cleaned.lower().startswith("select") or ";" in cleaned or any(w in words for w in BLOCKED_WORDS):
        raise ValueError("Only a single read-only SELECT query is allowed.")
    df = pd.read_sql(text(f"SELECT * FROM ({cleaned}) AS result LIMIT 50"), engine)
    return json.loads(df.to_json(orient="records", date_format="iso"))


if __name__ == "__main__":
    mcp.run()   # talks to the AI assistant through standard input/output