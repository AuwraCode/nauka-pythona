import pytest

from solution import free_slots, merge_intervals

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(
    ("intervals", "expected"),
    [([(1, 3), (8, 10), (2, 6), (15, 18)], [(1, 6), (8, 10), (15, 18)]), ([(1, 4), (4, 5)], [(1, 5)])],
)
def test_example_merge_intervals(intervals, expected):
    result = merge_intervals(intervals)
    assert result == expected, f"merge_intervals({intervals!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(
    ("busy", "day_start", "day_end", "expected"),
    [([(12, 13), (9, 10), (10, 11)], 8, 17, [(8, 9), (11, 12), (13, 17)]), ([], 8, 17, [(8, 17)])],
)
def test_example_free_slots(busy, day_start, day_end, expected):
    result = free_slots(busy, day_start, day_end)
    assert result == expected, (
        f"free_slots({busy!r}, {day_start!r}, {day_end!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("intervals", "expected"),
    [
        ([], []),
        ([(5, 7)], [(5, 7)]),
        ([(1, 3), (2, 6)], [(1, 6)]),
        ([(1, 2), (3, 4)], [(1, 2), (3, 4)]),  # bez wspólnego punktu
        ([(1, 10), (2, 5)], [(1, 10)]),  # przedział zawarty w innym
        ([(1, 10), (2, 3), (4, 5)], [(1, 10)]),
        ([(6, 8), (1, 9), (2, 4), (4, 7)], [(1, 9)]),
        ([(5, 5), (5, 5)], [(5, 5)]),  # przedziały jednopunktowe
        ([(1, 5), (1, 3)], [(1, 5)]),  # ten sam początek
        ([(-5, -1), (-2, 2)], [(-5, 2)]),  # liczby ujemne
        ([(8, 10), (15, 18), (1, 3), (2, 6), (17, 20)], [(1, 6), (8, 10), (15, 20)]),
        ([(1, 3), (4, 6), (2, 5)], [(1, 6)]),  # środkowy przedział łączy dwa pozostałe
    ],
)
def test_merge_intervals(intervals, expected):
    result = merge_intervals(intervals)
    assert result == expected, f"merge_intervals({intervals!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_merge_intervals_long_chain():
    chain = [(i, i + 2) for i in range(0, 600, 2)][::-1]  # 300 stykających się przedziałów, od końca
    expected = [(0, 600)]
    result = merge_intervals(chain)
    assert result == expected, (
        f"merge_intervals(<300 stykających się przedziałów od (598, 600) do (0, 2)>) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_merge_intervals_many_separate():
    separate = [(i, i + 1) for i in range(0, 1000, 2)][::-1]  # 500 rozłącznych przedziałów, od końca
    expected = sorted(separate)
    result = merge_intervals(separate)
    assert result == expected, (
        f"merge_intervals(<500 rozłącznych przedziałów od (998, 999) do (0, 1)>) "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_merge_intervals_does_not_change_input():
    intervals = [(3, 4), (1, 2)]
    expected = [(3, 4), (1, 2)]
    merge_intervals(intervals)
    result = intervals
    assert result == expected, (
        f"intervals po wywołaniu merge_intervals(intervals) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("intervals", [[(3, 1)], [(1, 2), (5, 4)]])
def test_merge_intervals_rejects_reversed_interval(intervals):
    with pytest.raises(ValueError):
        merge_intervals(intervals)


@pytest.mark.parametrize("intervals", [None, (1, 2), "1-3"])
def test_merge_intervals_rejects_non_list(intervals):
    with pytest.raises(TypeError):
        merge_intervals(intervals)


@pytest.mark.parametrize(
    ("busy", "day_start", "day_end", "expected"),
    [
        ([(8, 17)], 8, 17, []),  # cały dzień zajęty
        ([(8, 12), (12, 17)], 8, 17, []),
        ([(10, 12), (8, 11), (11, 17)], 8, 17, []),
        ([(8, 9), (16, 17)], 8, 17, [(9, 16)]),  # terminy na granicach dnia
        ([(9, 10)], 9, 10, []),
        ([], 8, 8, []),  # dzień o zerowej długości
        ([(14, 16), (9, 12), (10, 13)], 9, 18, [(13, 14), (16, 18)]),
        ([(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)], 0, 10, [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)]),
    ],
)
def test_free_slots(busy, day_start, day_end, expected):
    result = free_slots(busy, day_start, day_end)
    assert result == expected, (
        f"free_slots({busy!r}, {day_start!r}, {day_end!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_free_slots_does_not_change_input():
    busy = [(12, 13), (9, 10)]
    expected = [(12, 13), (9, 10)]
    free_slots(busy, 8, 17)
    result = busy
    assert result == expected, (
        f"busy po wywołaniu free_slots(busy, 8, 17) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("busy", "day_start", "day_end"),
    [
        ([], 17, 8),  # dzień kończy się przed początkiem
        ([(7, 9)], 8, 17),  # termin zaczyna się przed dniem
        ([(16, 18)], 8, 17),  # termin kończy się po dniu
        ([(10, 9)], 8, 17),  # odwrócony przedział
    ],
)
def test_free_slots_rejects_invalid_values(busy, day_start, day_end):
    with pytest.raises(ValueError):
        free_slots(busy, day_start, day_end)


def test_free_slots_rejects_non_list():
    with pytest.raises(TypeError):
        free_slots(None, 8, 17)
