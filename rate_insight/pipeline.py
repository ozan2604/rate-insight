"""Run the pipeline: download TCMB bulletins and save them to SQLite.

Usage:
    python -m rate_insight.pipeline
    python -m rate_insight.pipeline --date 2026-12-18
    python -m rate_insight.pipeline --days 30
"""

import argparse
from datetime import date, timedelta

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


def backfill(days: int, db_path=DEFAULT_DB_PATH, today: date | None = None) -> int:
    """Load every bulletin of the last `days` days, oldest first."""
    today = today or date.today()
    total = 0
    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        if day.weekday() >= 5:  # 5 = Saturday, 6 = Sunday: TCMB does not publish
            continue
        try:
            total += run(day, db_path)
        except httpx2.HTTPStatusError as error:
            if error.response.status_code != 404:
                raise
            print(f"Skipped {day}: no bulletin (holiday, or not published yet)")
    print(f"Done: {total} rates saved")
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Load TCMB exchange rates into SQLite.")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--date", type=date.fromisoformat, help="Day to load, as YYYY-MM-DD")
    choice.add_argument("--days", type=int, help="Load every bulletin of the last N days")
    args = parser.parse_args()

    if args.days:
        backfill(args.days)
        return

    try:
        run(args.date)
    except httpx2.HTTPStatusError as error:
        if error.response.status_code == 404:
            raise SystemExit(f"No bulletin for {args.date}: TCMB does not publish on weekends and holidays.")
        raise


if __name__ == "__main__":
    main()