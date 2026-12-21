from rate_insight.analysis import daily_changes, latest_rates, rate_history


def test_latest_rates_returns_only_the_most_recent_day(conn):
    rates = latest_rates(conn)

    assert {rate["rate_date"] for rate in rates} == {"2026-12-21"}
    assert [rate["currency_code"] for rate in rates] == ["EUR", "USD", "XDR"]


def test_rate_history_is_limited_and_oldest_first(conn):
    history = rate_history(conn, "USD", days=2)

    assert [row["rate_date"] for row in history] == ["2026-12-18", "2026-12-21"]
    assert [row["forex_selling"] for row in history] == [51.00, 51.51]


def test_rate_history_of_unknown_currency_is_empty(conn):
    assert rate_history(conn, "ABC", days=30) == []


def test_daily_changes_compare_with_the_previous_bulletin(conn):
    changes = {row["currency_code"]: row for row in daily_changes(conn)}

    assert changes["USD"]["previous_selling"] == 51.00
    assert changes["USD"]["change_pct"] == 1.0
    assert changes["EUR"]["change_pct"] == 0.0


def test_daily_changes_skip_currencies_without_a_selling_rate(conn):
    codes = [row["currency_code"] for row in daily_changes(conn)]

    assert "XDR" not in codes
    assert codes == ["USD", "EUR"]