"""Store exchange rates in a local SQLite database."""

import sqlite3
from dataclasses import asdict
from pathlib import Path

from rate_insight.tcmb import ExchangeRate

DEFAULT_DB_PATH = Path("data/rate_insight.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS exchange_rates (
    rate_date        TEXT    NOT NULL,
    currency_code    TEXT    NOT NULL,
    unit             INTEGER NOT NULL,
    forex_buying     REAL,
    forex_selling    REAL,
    banknote_buying  REAL,
    banknote_selling REAL,
    PRIMARY KEY (rate_date, currency_code)
)
"""


def connect(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open the database and make sure the table exists.

    FastAPI may open the connection and use it in different worker threads
    during one request, so SQLite's same-thread check is turned off. Each
    request still gets its own connection.
    """
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.execute(SCHEMA)
    return conn


def save_rates(conn: sqlite3.Connection, rates: list[ExchangeRate]) -> int:
    """Insert rates, replacing any row for the same day and currency."""
    rows = [{**asdict(rate), "rate_date": rate.rate_date.isoformat()} for rate in rates]
    with conn:
        conn.executemany(
            """
            INSERT OR REPLACE INTO exchange_rates (
                rate_date, currency_code, unit,
                forex_buying, forex_selling, banknote_buying, banknote_selling
            ) VALUES (
                :rate_date, :currency_code, :unit,
                :forex_buying, :forex_selling, :banknote_buying, :banknote_selling
            )
            """,
            rows,
        )
    return len(rows)