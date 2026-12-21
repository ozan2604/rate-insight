"""Download and parse the daily exchange rate bulletin of the TCMB."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, datetime

import httpx2

BASE_URL = "https://www.tcmb.gov.tr/kurlar"


@dataclass(frozen=True)
class ExchangeRate:
    rate_date: date
    currency_code: str
    unit: int
    forex_buying: float | None
    forex_selling: float | None
    banknote_buying: float | None
    banknote_selling: float | None


def build_url(day: date | None = None) -> str:
    """Return the bulletin URL: today's, or the archived one for a given day."""
    if day is None:
        return f"{BASE_URL}/today.xml"
    return f"{BASE_URL}/{day:%Y%m}/{day:%d%m%Y}.xml"


def fetch_rates_xml(day: date | None = None) -> bytes:
    """Download the bulletin as raw bytes, so the XML parser handles the encoding."""
    response = httpx2.get(build_url(day), timeout=10)
    response.raise_for_status()
    return response.content


def _to_float(text: str | None) -> float | None:
    if text is None or not text.strip():
        return None
    return float(text)


def parse_rates(xml_bytes: bytes) -> list[ExchangeRate]:
    """Turn a bulletin into one ExchangeRate per currency."""
    root = ET.fromstring(xml_bytes)
    rate_date = datetime.strptime(root.get("Tarih"), "%d.%m.%Y").date()

    rates = []
    for currency in root.findall("Currency"):
        rates.append(
            ExchangeRate(
                rate_date=rate_date,
                currency_code=currency.get("CurrencyCode"),
                unit=int(currency.findtext("Unit")),
                forex_buying=_to_float(currency.findtext("ForexBuying")),
                forex_selling=_to_float(currency.findtext("ForexSelling")),
                banknote_buying=_to_float(currency.findtext("BanknoteBuying")),
                banknote_selling=_to_float(currency.findtext("BanknoteSelling")),
            )
        )
    return rates