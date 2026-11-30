# Rozwiązanie wzorcowe — testy remind_unpaid z podmienionym zegarem i bramką SMS.
import datetime
from unittest.mock import Mock

import pytest

import target

TODAY = datetime.date(2026, 3, 9)  # stałe „dziś” — wynik nie zależy od dnia uruchomienia
TOMORROW = TODAY + datetime.timedelta(days=1)
PHONE = "+48 600 100 200"


def invoice(number, due, paid=False, phone=PHONE):
    """Faktura w postaci, jakiej oczekuje remind_unpaid."""
    return {"number": number, "phone": phone, "due": due, "paid": paid}


@pytest.fixture
def sms(monkeypatch):
    # stub zegara: today() zawsze zwraca TODAY
    monkeypatch.setattr(target, "today", lambda: TODAY)
    # mock bramki: zamiast wysyłać, zapamiętuje każde wywołanie
    fake = Mock()
    monkeypatch.setattr(target, "send_sms", fake)
    return fake


def test_reminds_about_unpaid_invoice_due_tomorrow(sms):
    assert target.remind_unpaid([invoice("FV/1", TOMORROW)]) == ["FV/1"]
    sms.assert_called_once_with(PHONE, "Jutro mija termin płatności faktury FV/1.")


def test_skips_paid_invoice(sms):
    assert target.remind_unpaid([invoice("FV/1", TOMORROW, paid=True)]) == []
    sms.assert_not_called()


@pytest.mark.parametrize(
    "due",
    [TODAY, TODAY - datetime.timedelta(days=3), TOMORROW + datetime.timedelta(days=1)],
    ids=["dzis", "po terminie", "pojutrze"],
)
def test_skips_invoice_not_due_tomorrow(sms, due):
    assert target.remind_unpaid([invoice("FV/1", due)]) == []
    sms.assert_not_called()


def test_reminds_about_every_invoice_due_tomorrow(sms):
    invoices = [
        invoice("FV/1", TOMORROW, phone="+48 111"),
        invoice("FV/2", TODAY, phone="+48 222"),
        invoice("FV/3", TOMORROW, phone="+48 333"),
    ]
    assert target.remind_unpaid(invoices) == ["FV/1", "FV/3"]
    assert sms.call_count == 2


def test_gateway_error_skips_only_that_invoice(sms):
    # pierwsze wywołanie zgłasza błąd, drugie się udaje
    sms.side_effect = [ConnectionError("bramka nie odpowiada"), None]
    invoices = [invoice("FV/1", TOMORROW), invoice("FV/2", TOMORROW)]
    assert target.remind_unpaid(invoices) == ["FV/2"]
    assert sms.call_count == 2
