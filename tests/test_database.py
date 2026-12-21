from datetime import date

from rate_insight.database import connect, save_rates
from rate_insight.tcmb import ExchangeRate


def make_rate(code: str, selling: float) -> ExchangeRate:
    return ExchangeRate(
        rate_date=date(2026, 12, 18),
        currency_code=code,
        unit=1,
        forex_buying=selling - 0.1,
        forex_selling=selling,
        banknote_buying=None,
        banknote_selling=None,
    )


def test_save_rates_writes_rows():
    conn = connect(":memory:")

    saved = save_rates(conn, [make_rate("USD", 51.44), make_rate("EUR", 55.0)])

    assert saved == 2
    assert conn.execute("SELECT COUNT(*) FROM exchange_rates").fetchone()[0] == 2


def test_saving_the_same_day_twice_does_not_duplicate():
    conn = connect(":memory:")

    save_rates(conn, [make_rate("USD", 51.44)])
    save_rates(conn, [make_rate("USD", 52.00)])

    rows = conn.execute("SELECT forex_selling FROM exchange_rates").fetchall()
    assert rows == [(52.00,)]