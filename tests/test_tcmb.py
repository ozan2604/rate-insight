from datetime import date

from rate_insight.tcmb import build_url, parse_rates

SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="18.12.2026" Date="12/18/2026" Bulten_No="2026/239">
    <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD">
        <Unit>1</Unit>
        <Isim>ABD DOLARI</Isim>
        <ForexBuying>51.3481</ForexBuying>
        <ForexSelling>51.4406</ForexSelling>
        <BanknoteBuying>51.3122</BanknoteBuying>
        <BanknoteSelling>51.5178</BanknoteSelling>
    </Currency>
    <Currency CrossOrder="0" Kod="XDR" CurrencyCode="XDR">
        <Unit>1</Unit>
        <Isim>ÖZEL ÇEKME HAKKI (SDR)</Isim>
        <ForexBuying>68.2662</ForexBuying>
        <ForexSelling/>
        <BanknoteBuying/>
        <BanknoteSelling/>
    </Currency>
</Tarih_Date>
""".encode("utf-8")


def test_build_url_for_today():
    assert build_url() == "https://www.tcmb.gov.tr/kurlar/today.xml"


def test_build_url_for_a_past_day():
    assert build_url(date(2026, 12, 18)) == "https://www.tcmb.gov.tr/kurlar/202612/18122026.xml"


def test_parse_rates_reads_every_currency():
    rates = parse_rates(SAMPLE_XML)

    assert [rate.currency_code for rate in rates] == ["USD", "XDR"]
    assert rates[0].rate_date == date(2026, 12, 18)
    assert rates[0].forex_selling == 51.4406


def test_parse_rates_turns_empty_values_into_none():
    xdr = parse_rates(SAMPLE_XML)[1]

    assert xdr.forex_buying == 68.2662
    assert xdr.forex_selling is None
    assert xdr.banknote_buying is None