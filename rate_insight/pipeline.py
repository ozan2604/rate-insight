"""Run the pipeline: download a TCMB bulletin and save it to SQLite.

Usage:
    python -m rate_insight.pipeline
    python -m rate_insight.pipeline --date 2026-12-18
"""

import argparse
from datetime import date

import httpx2

from rate_insight.database import DEFAULT_DB_PATH, connect, save_rates
from rate_insight.tcmb import fetch_rates_xml, parse_rates


def run(day: date | None = None, db_path=DEFAULT_DB_PATH) -> int:
    rates = parse_rates(fetch_rates_xml(day))
    conn = connect(db_path)
    try:
        saved = save_rates(conn, rates)
    finally:
        conn.close()
    print(f"Saved {saved} rates for {rates[0].rate_date} into {db_path}")
    return saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Load TCMB exchange rates into SQLite.")
    parser.add_argument("--date", type=date.fromisoformat, help="Day to load, as YYYY-MM-DD")
    args = parser.parse_args()
    try:
        run(args.date)
    except httpx2.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise SystemExit(f"No bulletin for {args.date}: TCMB does not publish on weekends and holidays.")
        raise


if __name__ == "__main__":
    main()