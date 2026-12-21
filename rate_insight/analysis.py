"""SQL queries that turn stored rates into answers for the API."""

import sqlite3


def _fetch_all(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[dict]:
    """Run a query and return each row as a dict keyed by column name."""
    cursor = conn.execute(sql, params)
    columns = [description[0] for description in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def latest_rates(conn: sqlite3.Connection) -> list[dict]:
    """Every currency from the most recent bulletin in the database."""
    return _fetch_all(
        conn,
        """
        SELECT rate_date, currency_code, unit, forex_buying, forex_selling
        FROM exchange_rates
        WHERE rate_date = (SELECT MAX(rate_date) FROM exchange_rates)
        ORDER BY currency_code
        """,
    )


def rate_history(conn: sqlite3.Connection, currency_code: str, days: int) -> list[dict]:
    """The last `days` bulletins for one currency, oldest first."""
    return _fetch_all(
        conn,
        """
        SELECT rate_date, currency_code, unit, forex_buying, forex_selling
        FROM (
            SELECT *
            FROM exchange_rates
            WHERE currency_code = ?
            ORDER BY rate_date DESC
            LIMIT ?
        )
        ORDER BY rate_date
        """,
        (currency_code, days),
    )


def daily_changes(conn: sqlite3.Connection) -> list[dict]:
    """Change in each currency's selling rate since its previous bulletin."""
    return _fetch_all(
        conn,
        """
        WITH ranked AS (
            SELECT
                currency_code,
                rate_date,
                forex_selling,
                LAG(forex_selling) OVER (
                    PARTITION BY currency_code ORDER BY rate_date
                ) AS previous_selling,
                ROW_NUMBER() OVER (
                    PARTITION BY currency_code ORDER BY rate_date DESC
                ) AS recency
            FROM exchange_rates
            WHERE forex_selling IS NOT NULL
        )
        SELECT
            currency_code,
            rate_date,
            forex_selling,
            previous_selling,
            ROUND((forex_selling - previous_selling) / previous_selling * 100, 4) AS change_pct
        FROM ranked
        WHERE recency = 1 AND previous_selling IS NOT NULL
        ORDER BY change_pct DESC
        """,
    )