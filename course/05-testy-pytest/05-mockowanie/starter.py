# Mockowanie — napisz testy remind_unpaid, podmieniając today i send_sms.
import datetime
from unittest.mock import Mock

import pytest

import target


def test_empty_list_sends_nothing():
    assert target.remind_unpaid([]) == []


# TODO: w testach podmień target.today (monkeypatch.setattr) na funkcję zwracającą stałą datę
# i target.send_sms na Mock — potem sprawdzaj wynik i wywołania mocka (razem co najmniej 5 testów).
