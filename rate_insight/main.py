"""FastAPI application entry point."""

import sqlite3
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rate_insight import __version__
from rate_insight.analysis import daily_changes, latest_rates, rate_history
from rate_insight.database import connect

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="Rate Insight",
    description="Turkish interest and exchange rate data pipeline with a decision-support API.",
    version=__version__,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class Rate(BaseModel):
    rate_date: date
    currency_code: str
    unit: int
    forex_buying: float | None
    forex_selling: float | None


class RateChange(BaseModel):
    currency_code: str
    rate_date: date
    forex_selling: float
    previous_selling: float
    change_pct: float


def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a database connection for one request and close it afterwards."""
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


Connection = Annotated[sqlite3.Connection, Depends(get_connection)]


@app.get("/")
def root() -> dict[str, str]:
    """Point visitors to the interactive API docs."""
    return {"message": "Rate Insight API is running.", "docs": "/docs", "dashboard": "/dashboard"}


@app.get("/dashboard", include_in_schema=False)
def dashboard() -> FileResponse:
    """Serve the dashboard page; its script reads the /rates endpoints."""
    return FileResponse(STATIC_DIR / "dashboard.html")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is up, for monitoring and quick checks."""
    return {"status": "ok", "version": __version__}


@app.get("/rates/latest", response_model=list[Rate])
def get_latest_rates(conn: Connection):
    """Every currency from the most recent bulletin."""
    return latest_rates(conn)


@app.get("/rates/changes", response_model=list[RateChange])
def get_daily_changes(conn: Connection):
    """Change in selling rate since the previous bulletin, biggest rise first."""
    return daily_changes(conn)


@app.get("/rates/{currency_code}/history", response_model=list[Rate])
def get_rate_history(
    currency_code: str,
    conn: Connection,
    days: Annotated[int, Query(ge=1, le=365, description="How many recent bulletins")] = 30,
):
    """The most recent bulletins for one currency, oldest first."""
    code = currency_code.upper()
    history = rate_history(conn, code, days)
    if not history:
        raise HTTPException(status_code=404, detail=f"No rates found for {code}")
    return history