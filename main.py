"""
Concurrent Business Analysis Orchestration — entry point.

Usage:
  python main.py                    # type/paste your request interactively
  python main.py --sample           # run built-in Northwind demo data
  python main.py --file request.txt # read request from a file
  python main.py --stream           # interactive + stream specialist output
  python main.py -h                 # help

Prerequisites:
  1. pip install -r requirements.txt
  2. Copy .env.example to .env (FOUNDRY_PROJECT_ENDPOINT, FOUNDRY_MODEL)
  3. az login
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.env_loader import load_configuration, resolve_secrets_path

_secrets_loaded_from = load_configuration(PROJECT_ROOT)

from config.settings import get_settings
from manager.business_analysis_manager import BusinessAnalysisManager

SAMPLE_BUSINESS_REQUEST = """
Company: Northwind Analytics (B2B SaaS — workflow automation)

Period: Q1 2026 vs Q1 2025

Sales:
- ARR grew 18% YoY; net new ARR $2.1M
- Enterprise segment +32%; SMB segment -4%
- Top products: Workflow Pro (+24%), Integrations Hub (+15%), Legacy Forms (-12%)
- Sales cycle lengthened 12% in enterprise; win rate stable at 28%

Customers:
- New logos: 340 (+22% YoY); expansion revenue 62% of net new ARR
- Logo churn 6.2% (up from 4.8%); NRR 108%
- Segments: Mid-market highest churn; enterprise lowest churn, longest cycles
- Product usage: Integrations Hub correlates with lower churn

Revenue & profitability:
- Gross margin 78%; R&D 34% of revenue; S&M 38%
- Operating margin -6% (improving from -11%)
- Cash runway 22 months
- Risks: competitor pricing pressure in SMB; dependency on two cloud marketplaces

Please produce a full executive business analysis for leadership.
""".strip()


def read_interactive_request() -> str:
    """Read multiline business data from the terminal."""
    print("=" * 72)
    print("Business Analysis Request")
    print("=" * 72)
    print(
        "Type or paste your company data (sales, customers, revenue, goals, etc.).\n"
        "When finished, press Enter twice on a blank line.\n"
    )
    lines: list[str] = []
    blank_lines = 0

    while True:
        try:
            line = input()
        except EOFError:
            break
        if not line.strip():
            blank_lines += 1
            if blank_lines >= 2 and lines:
                break
            continue
        blank_lines = 0
        lines.append(line)

    text = "\n".join(lines).strip()
    if not text:
        print("Error: No request entered. Try again or use: python main.py --sample", file=sys.stderr)
        sys.exit(1)
    return text


def load_request_from_file(path: Path) -> str:
    if not path.is_file():
        print(f"Error: File not found: {path}", file=sys.stderr)
        sys.exit(1)
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        print(f"Error: File is empty: {path}", file=sys.stderr)
        sys.exit(1)
    return text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run concurrent sales/customer/revenue analysis and produce an executive report.",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use built-in sample data (Northwind Analytics) instead of typing input.",
    )
    parser.add_argument(
        "--file",
        "-f",
        type=Path,
        metavar="PATH",
        help="Read the business request from a text file.",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Stream each specialist agent's output while generating.",
    )
    return parser.parse_args()


def resolve_business_request(args: argparse.Namespace) -> str:
    if args.sample and args.file:
        print("Error: Use either --sample or --file, not both.", file=sys.stderr)
        sys.exit(1)
    if args.sample:
        return SAMPLE_BUSINESS_REQUEST
    if args.file:
        return load_request_from_file(args.file)
    return read_interactive_request()


def _print_data_sources(settings) -> None:
    print("Data source per agent (one option each):")
    print(f"  SalesAnalysisAgent    -> FILE  {settings.data_file_path or '(not set - prompt only)'}")
    print(f"  CustomerAnalysisAgent -> SQL   {settings.sqlite_path or '(not set - prompt only)'}")
    print(f"  RevenueAnalysisAgent  -> API   {settings.api_base_url or '(not set - prompt only)'}")
    print()


async def run(business_request: str, *, use_streaming: bool = False) -> None:
    secrets_path = resolve_secrets_path(PROJECT_ROOT)
    if _secrets_loaded_from:
        print(f"Secrets loaded from: {_secrets_loaded_from}")
    elif secrets_path.exists():
        print(f"Secrets file found: {secrets_path}")
    else:
        print(
            f"No secrets file at {secrets_path} (API key auth needs FOUNDRY_API_KEY there, "
            "or use az login)\n"
        )

    settings = get_settings()
    _print_data_sources(settings)
    manager = BusinessAnalysisManager(settings)

    print("=" * 72)
    print("Concurrent Orchestration — Business Analysis")
    print("=" * 72)
    print("\nYour request:")
    print("-" * 72)
    preview = business_request if len(business_request) <= 500 else business_request[:500] + "\n... (truncated)"
    print(preview)
    print("-" * 72)
    print("\nFanning out to Sales, Customer, and Revenue agents in parallel...\n")

    report = await manager.run_analysis(business_request, stream=use_streaming)

    print("\n" + "=" * 72)
    print("EXECUTIVE BUSINESS REPORT")
    print("=" * 72 + "\n")
    print(report)


def main() -> None:
    args = parse_args()
    business_request = resolve_business_request(args)
    asyncio.run(run(business_request, use_streaming=args.stream))


if __name__ == "__main__":
    main()
