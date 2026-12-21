# Rate Insight

A small decision-support system for Turkish interest and exchange rates:
a Python data pipeline that collects rates from the Central Bank of the Republic
of Türkiye (TCMB), stores them in SQLite, serves analysis through a FastAPI
backend, shows it on a dashboard, and uses an LLM to comment on the data, with
its output checked against the numbers.

## Roadmap

- [x] Step 1: Project skeleton and FastAPI service
- [x] Step 2: Data pipeline (TCMB rates into SQLite)
- [x] Step 3: SQL analysis exposed through API endpoints
- [x] Step 4: Decision-support dashboard
- [ ] Step 5: LLM commentary with output validation
- [ ] Step 6: Tests, documentation and release

## Setup

Requires Python 3.12 or later.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Load data

```powershell
python -m rate_insight.pipeline                     # today's bulletin
python -m rate_insight.pipeline --date 2026-12-18   # one past day
python -m rate_insight.pipeline --days 30           # every bulletin of the last 30 days
```

## Run the API and the dashboard

```powershell
uvicorn rate_insight.main:app --reload
```

- Dashboard: http://127.0.0.1:8000/dashboard
- Interactive API docs: http://127.0.0.1:8000/docs

The dashboard shows the latest USD, EUR and GBP rates, every currency's change
since the previous bulletin, and the history of any currency. Each chart can
also be read as a table. It reads the same API endpoints listed below.

| Endpoint | Returns |
|---|---|
| `GET /rates/latest` | Every currency from the most recent bulletin |
| `GET /rates/changes` | Change in selling rate since the previous bulletin, biggest rise first |
| `GET /rates/{currency_code}/history?days=30` | The most recent bulletins for one currency, oldest first |
| `GET /health` | Service status and version |

## Test

```powershell
pytest
```