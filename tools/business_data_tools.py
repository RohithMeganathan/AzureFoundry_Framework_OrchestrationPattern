"""
Business data tools — one source per specialist agent:

  SalesAnalysisAgent    → read_business_data_file  (DATA_FILE_PATH)
  CustomerAnalysisAgent → run_sql_query            (BUSINESS_SQLITE_PATH)
  RevenueAnalysisAgent  → fetch_business_api       (BUSINESS_API_BASE_URL)
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from typing import Annotated, Any
from urllib.error import URLError
from urllib.request import Request, urlopen

from agent_framework import tool
from pydantic import Field

from config.settings import Settings

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

_FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA)\b",
    re.IGNORECASE,
)

SALES_TOOL_SUFFIX = """

IMPORTANT — Your data source is the FILE tool (read_business_data_file):
- Call read_business_data_file FIRST to load sales metrics before analyzing.
- Use only numbers from that tool or from the user's message — do not invent figures.
"""

CUSTOMER_TOOL_SUFFIX = """

IMPORTANT — Your data source is the SQL tool (run_sql_query):
- Call run_sql_query FIRST (e.g. SELECT * FROM customer_metrics) before analyzing.
- Use only numbers from query results or the user's message — do not invent figures.
"""

REVENUE_TOOL_SUFFIX = """

IMPORTANT — Your data source is the API tool (fetch_business_api):
- Call fetch_business_api FIRST to load revenue/financial metrics before analyzing.
- Use only numbers from the API response or the user's message — do not invent figures.
"""


@dataclass(frozen=True)
class AgentTools:
    """One dedicated tool list per specialist (empty if that source is not configured)."""

    sales: list[Any]
    customer: list[Any]
    revenue: list[Any]


def _resolve_path(path: str) -> Path:
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = PROJECT_ROOT / candidate
    return candidate.resolve()


def _read_path_content(path: Path, max_chars: int = 80_000) -> str:
    if not path.is_file():
        return f"Error: File not found: {path}"
    text = path.read_text(encoding="utf-8")
    if len(text) > max_chars:
        return text[:max_chars] + f"\n\n... (truncated, total {len(text)} chars)"
    if path.suffix.lower() == ".json":
        try:
            return json.dumps(json.loads(text), indent=2)
        except json.JSONDecodeError:
            pass
    return text


@tool(approval_mode="never_require")
def read_business_data_file(
    file_name: Annotated[
        str | None,
        Field(
            description=(
                "File under data/ (e.g. sample_business_metrics.json), "
                "or omit to use DATA_FILE_PATH from .env."
            ),
        ),
    ] = None,
) -> str:
    """Read business metrics from a local JSON, CSV, or text file (Sales agent)."""
    if file_name:
        path = _resolve_path(str(DATA_DIR / file_name))
    else:
        env_path = os.environ.get("DATA_FILE_PATH", "").strip()
        if not env_path:
            return "Error: No file_name given and DATA_FILE_PATH is not set in .env"
        path = _resolve_path(env_path)
    return _read_path_content(path)


@tool(approval_mode="never_require")
def run_sql_query(
    query: Annotated[str, Field(description="Read-only SQL SELECT query.")],
) -> str:
    """Run a read-only SELECT on the configured SQLite DB (Customer agent)."""
    db_path = os.environ.get("BUSINESS_SQLITE_PATH", "").strip()
    if not db_path:
        return "Error: BUSINESS_SQLITE_PATH is not set in .env"

    normalized = query.strip()
    if not normalized.upper().startswith("SELECT"):
        return "Error: Only SELECT queries are allowed."
    if _FORBIDDEN_SQL.search(normalized):
        return "Error: Query contains forbidden keywords."

    path = _resolve_path(db_path)
    if not path.is_file():
        return f"Error: Database file not found: {path}"

    try:
        with sqlite3.connect(path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(normalized)
            rows = cursor.fetchmany(200)
            if not rows:
                return "Query returned 0 rows."
            headers = rows[0].keys()
            buffer = StringIO()
            writer = csv.writer(buffer)
            writer.writerow(headers)
            for row in rows:
                writer.writerow([row[h] for h in headers])
            result = buffer.getvalue()
            if len(rows) == 200:
                result += "\n(note: output limited to 200 rows)"
            return result
    except sqlite3.Error as exc:
        return f"SQL error: {exc}"


@tool(approval_mode="never_require")
def fetch_business_api(
    path: Annotated[
        str,
        Field(description="Path appended to BUSINESS_API_BASE_URL, e.g. /api/revenue"),
    ] = "/",
    api_key_header: Annotated[
        str | None,
        Field(description="Optional API key header name, e.g. X-API-Key"),
    ] = None,
) -> str:
    """Fetch JSON or text from the configured business API (Revenue agent)."""
    base = os.environ.get("BUSINESS_API_BASE_URL", "").strip().rstrip("/")
    if not base:
        return "Error: BUSINESS_API_BASE_URL is not set in .env"

    url = f"{base}{path if path.startswith('/') else '/' + path}"
    headers: dict[str, str] = {"Accept": "application/json"}
    api_key = os.environ.get("BUSINESS_API_KEY", "").strip()
    header_name = api_key_header or os.environ.get("BUSINESS_API_KEY_HEADER", "X-API-Key")
    if api_key:
        headers[header_name] = api_key

    try:
        request = Request(url, headers=headers, method="GET")
        with urlopen(request, timeout=30) as response:  # noqa: S310
            body = response.read().decode("utf-8", errors="replace")
            if len(body) > 80_000:
                return body[:80_000] + f"\n... (truncated, total {len(body)} chars)"
            return body
    except URLError as exc:
        return f"API error: {exc}"


def build_agent_tools(settings: Settings) -> AgentTools:
    """Assign exactly one tool type per specialist when its .env source is configured."""
    return AgentTools(
        sales=[read_business_data_file] if settings.data_file_path else [],
        customer=[run_sql_query] if settings.sqlite_path else [],
        revenue=[fetch_business_api] if settings.api_base_url else [],
    )
