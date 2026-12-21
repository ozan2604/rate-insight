# Rate Insight

A small decision-support system for Turkish interest and exchange rates:
a Python data pipeline that collects rates from the Central Bank of the Republic
of Türkiye (TCMB), stores them in SQLite, serves analysis through a FastAPI
backend, shows it on a dashboard, and uses an LLM to comment on the data, with
its output checked against the numbers.

## Roadmap

- [x] Step 1: Project skeleton and FastAPI service
- [x] Step 2: Data pipeline (TCMB rates into SQLite)
- [ ] Step 3: SQL analysis exposed through API endpoints
- [ ] Step 4: Decision-support dashboard
- [ ] Step 5: LLM commentary with output validation
- [ ] Step 6: Tests, documentation and release

## Setup

Requires Python 3.12 or later.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

## Run

Load the TCMB exchange rates into `data/rate_insight.db`:

```powershell
python -m rate_insight.pipeline
python -m rate_insight.pipeline --date 2026-12-18
```

Start the API:

```powershell
uvicorn rate_insight.main:app --reload
```

Then open http://127.0.0.1:8000/docs for the interactive API docs.

## Test

```powershell
pytest
```
