"""
Create data/business.db with sample tables for SQL tool demos.

Run once:
  python scripts/seed_sample_database.py
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "business.db"


def main() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(
            """
            CREATE TABLE sales_by_product (
                product TEXT PRIMARY KEY,
                revenue_usd REAL,
                growth_pct REAL
            );
            CREATE TABLE customer_metrics (
                metric TEXT PRIMARY KEY,
                value REAL,
                unit TEXT
            );
            CREATE TABLE revenue_summary (
                metric TEXT PRIMARY KEY,
                value REAL,
                unit TEXT
            );

            INSERT INTO sales_by_product VALUES
                ('Workflow Pro', 4200000, 24),
                ('Integrations Hub', 1800000, 15),
                ('Legacy Forms', 600000, -12);

            INSERT INTO customer_metrics VALUES
                ('new_logos', 340, 'count'),
                ('logo_churn_pct', 6.2, 'percent'),
                ('nrr_pct', 108, 'percent');

            INSERT INTO revenue_summary VALUES
                ('gross_margin_pct', 78, 'percent'),
                ('operating_margin_pct', -6, 'percent'),
                ('cash_runway_months', 22, 'months');
            """
        )
    print(f"Created {DB_PATH}")


if __name__ == "__main__":
    main()
