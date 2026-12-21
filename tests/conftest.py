from datetime import date

import pytest

from rate_insight.database import connect, save_rates
from rate_insight.tcmb import ExchangeRate


def make_rate(day: date, code: str, selling: float | None) -> ExchangeRate:
    return ExchangeRate(
        rate_date=day,
        currency_code=code,
        unit=1,
        forex_buying=None if selling is None else selling - 0.1,
        forex_selling=selling,
        banknote_buying=None,
        banknote_selling=None,
    )


@pytest.fixture
def conn():
    """An in-memory database with three bulletins of sample data."""
    conn = connect(":memory:")
    save_rates(
        conn,
        [
            make_rate(date(2026, 12, 17), "USD", 50.00),
            make_rate(date(2026, 12, 17), "EUR", 55.00),
            make_rate(date(2026, 12, 18), "USD", 51.00),
            make_rate(date(2026, 12, 18), "EUR", 54.45),
            make_rate(date(2026, 12, 18), "XDR", None),
            make_rate(date(2026, 12, 21), "USD", 51.51),
            make_rate(date(2026, 12, 21), "EUR", 54.45),
            make_rate(date(2026, 12, 21), "XDR", None),
        ],
    )
    yield conn
    conn.close()