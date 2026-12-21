"""FastAPI application entry point."""

from fastapi import FastAPI

from rate_insight import __version__

app = FastAPI(
    title="Rate Insight",
    description="Turkish interest and exchange rate data pipeline with a decision-support API.",
    version=__version__,
)


@app.get("/")
def root() -> dict[str, str]:
    """Point visitors to the interactive API docs."""
    return {"message": "Rate Insight API is running.", "docs": "/docs"}


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is up, for monitoring and quick checks."""
    return {"status": "ok", "version": __version__}
