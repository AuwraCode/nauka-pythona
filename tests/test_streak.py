"""Przypadki brzegowe liczenia serii dni (app/db.py: compute_streak, longest_streak)."""

from datetime import date, timedelta

import pytest

from app.db import compute_streak, longest_streak

TODAY = date(2026, 11, 29)


def days(*offsets: int) -> set[date]:
    """Dni aktywności podane jako „ile dni temu” (0 = dziś)."""
    return {TODAY - timedelta(days=offset) for offset in offsets}


@pytest.mark.parametrize(
    ("active", "expected"),
    [
        (set(), 0),  # brak aktywności
        (days(0), 1),  # tylko dziś
        (days(0, 1, 2), 3),
        (days(1), 1),  # dziś jeszcze nic — streak z wczoraj wciąż trwa
        (days(1, 2), 2),
        (days(2), 0),  # wczoraj przerwa → streak zgasł
        (days(0, 2, 3), 1),  # przerwa wczoraj przerywa ciąg
        (days(0, 1, 3, 4, 5), 2),
        (days(-1), 0),  # data z przyszłości (np. zmiana zegara) się nie liczy
    ],
)
def test_compute_streak(active, expected):
    assert compute_streak(active, TODAY) == expected


def test_streak_crosses_month_and_leap_day():
    active = {date(2028, 2, 28), date(2028, 2, 29), date(2028, 3, 1)}
    assert compute_streak(active, date(2028, 3, 1)) == 3


@pytest.mark.parametrize(
    ("active", "expected"),
    [
        (set(), 0),
        (days(5), 1),
        (days(0, 1, 2, 10, 11), 3),  # najdłuższa seria nie musi być obecną
        (days(30, 31, 32, 33, 0, 1), 4),
        (days(0, 2, 4), 1),
    ],
)
def test_longest_streak(active, expected):
    assert longest_streak(active) == expected
