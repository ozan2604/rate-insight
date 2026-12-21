from datetime import date

import httpx2

from rate_insight import pipeline


def test_backfill_skips_weekends_and_missing_bulletins(monkeypatch):
    requested_days = []

    def fake_run(day, db_path):
        requested_days.append(day)
        if day == date(2026, 12, 18):  # pretend this Friday was a holiday
            request = httpx2.Request("GET", "https://example.test")
            response = httpx2.Response(404, request=request)
            raise httpx2.HTTPStatusError("Not Found", request=request, response=response)
        return 22

    monkeypatch.setattr(pipeline, "run", fake_run)

    total = pipeline.backfill(5, db_path=":memory:", today=date(2026, 12, 21))

    # Dec 17 Thu, 18 Fri (holiday), 19 Sat, 20 Sun, 21 Mon
    assert requested_days == [date(2026, 12, 17), date(2026, 12, 18), date(2026, 12, 21)]
    assert total == 44