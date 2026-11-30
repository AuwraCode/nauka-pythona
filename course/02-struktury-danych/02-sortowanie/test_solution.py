import copy

import pytest

from solution import leaderboard, median, sort_words


@pytest.mark.parametrize(
    ("numbers", "expected"),
    [
        ([3, 1, 2], 2),  # nieparzysta liczba elementów
        ([4, 1, 3, 2], 2.5),  # parzysta — średnia dwóch środkowych
        ([5], 5),  # jeden element
        ([1, 2], 1.5),
        ([2, 4], 3.0),
        ([7, 7, 7, 7], 7.0),  # same powtórzenia
        ([-3, -1, -2], -2),  # liczby ujemne
        ([10, 1, 9, 2, 8], 8),  # po posortowaniu: [1, 2, 8, 9, 10]
        ([1.5, 0.5, 2.5], 1.5),  # floaty
    ],
)
def test_median(numbers, expected):
    call = f"median({numbers!r})"
    result = median(numbers)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_median_leaves_input_unchanged():
    numbers = [3, 1, 4, 1, 5]
    median(numbers)
    assert numbers == [3, 1, 4, 1, 5], (
        f"median([3, 1, 4, 1, 5]) nie może zmieniać listy wejściowej, a zmieniło ją na {numbers!r}"
    )


def test_median_rejects_empty_list():
    with pytest.raises(ValueError):
        median([])


@pytest.mark.parametrize("numbers", [None, "312", 5])
def test_median_rejects_non_list(numbers):
    with pytest.raises(TypeError):
        median(numbers)


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["pies", "Kot", "ara", "mysz"], ["ara", "Kot", "mysz", "pies"]),
        (["hipopotam", "kot", "mysz"], ["kot", "mysz", "hipopotam"]),  # same różne długości
        (["lis", "kot", "ara"], ["ara", "kot", "lis"]),  # same remisy długości
        (["Zebra", "antylopa", "bóbr", "Żubr"], ["bóbr", "Żubr", "Zebra", "antylopa"]),  # wielkie litery
        (["ala", "Ala", "b"], ["b", "ala", "Ala"]),  # różnica tylko w wielkości liter
        (["Ala", "ala", "b"], ["b", "Ala", "ala"]),  # — wtedy kolejność z wejścia
        (["słowo"], ["słowo"]),
        ([], []),  # pusta lista
    ],
)
def test_sort_words(words, expected):
    call = f"sort_words({words!r})"
    result = sort_words(words)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_sort_words_leaves_input_unchanged():
    words = ["pies", "Kot", "ara"]
    sort_words(words)
    assert words == ["pies", "Kot", "ara"], (
        f"sort_words(['pies', 'Kot', 'ara']) nie może zmieniać listy wejściowej, a zmieniło ją na {words!r}"
    )


@pytest.mark.parametrize("words", [None, "kot pies"])
def test_sort_words_rejects_non_list(words):
    with pytest.raises(TypeError):
        sort_words(words)


@pytest.mark.parametrize(
    ("players", "expected"),
    [
        ([["Ola", 50], ["Adam", 70], ["Ewa", 50]], ["Adam", "Ewa", "Ola"]),
        ([["Ola", 10], ["Ewa", 20], ["Adam", 30]], ["Adam", "Ewa", "Ola"]),
        ([["Zofia", 5], ["Bartek", 5], ["Ala", 5]], ["Ala", "Bartek", "Zofia"]),  # sam remis
        ([["Jan", -5], ["Iza", 0], ["Hubert", -10]], ["Iza", "Jan", "Hubert"]),  # wyniki ujemne
        ([["Kuba", 7.5], ["Ania", 7], ["Ola", 7.5]], ["Kuba", "Ola", "Ania"]),  # punkty z ułamkiem
        ([["Solo", 100]], ["Solo"]),
        ([], []),  # pusta lista
    ],
)
def test_leaderboard(players, expected):
    call = f"leaderboard({players!r})"
    result = leaderboard(players)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_leaderboard_leaves_input_unchanged():
    players = [["Ola", 50], ["Adam", 70], ["Ewa", 50]]
    snapshot = copy.deepcopy(players)
    leaderboard(players)
    assert players == snapshot, (
        f"leaderboard({snapshot!r}) nie może zmieniać listy wejściowej, a zmieniło ją na {players!r}"
    )


@pytest.mark.parametrize(
    "players",
    [
        None,
        "Ola 50",
        [["Ola", "50"]],  # punkty jako napis
        [["Adam", 70], ["Ola", "50"]],
        [["Ola", None]],
    ],
)
def test_leaderboard_rejects_wrong_types(players):
    with pytest.raises(TypeError):
        leaderboard(players)
