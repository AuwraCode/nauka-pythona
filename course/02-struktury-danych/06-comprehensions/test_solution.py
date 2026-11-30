import copy

import pytest

from solution import letter_positions, transpose, unique_domains


@pytest.mark.parametrize(
    ("emails", "expected"),
    [
        (["ala@Example.com", "bob@example.com", "ewa@poczta.pl"], {"example.com", "poczta.pl"}),
        (["jan@firma.pl"], {"firma.pl"}),
        (["a@X.PL", "b@x.pl", "c@x.Pl"], {"x.pl"}),  # wielkość liter się nie liczy
        (["kot.ala@gmail.com", "ala.kot@Gmail.com", "x@wp.pl"], {"gmail.com", "wp.pl"}),
        ([], set()),  # pusta lista — pusty zbiór
    ],
)
def test_unique_domains(emails, expected):
    call = f"unique_domains({emails!r})"
    result = unique_domains(emails)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_unique_domains_leaves_input_unchanged():
    emails = ["ala@Example.com", "bob@example.com"]
    unique_domains(emails)
    assert emails == ["ala@Example.com", "bob@example.com"], (
        f"unique_domains nie może zmieniać listy wejściowej, a zmieniło ją na {emails!r}"
    )


@pytest.mark.parametrize(
    "emails",
    [
        ["ala.example.com"],  # brak @
        ["a@b@c.pl"],  # dwa razy @
        ["ok@x.pl", "zly-adres"],  # jeden zły adres psuje całość
    ],
)
def test_unique_domains_rejects_invalid_address(emails):
    with pytest.raises(ValueError):
        unique_domains(emails)


@pytest.mark.parametrize("emails", [None, "ala@x.pl", ["ok@x.pl", None], [42]])
def test_unique_domains_rejects_wrong_types(emails):
    with pytest.raises(TypeError):
        unique_domains(emails)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("banan", {"b": [0], "a": [1, 3], "n": [2, 4]}),
        ("Ala ma", {"a": [0, 2, 5], "l": [1], "m": [4]}),  # spacja się nie liczy, ale zajmuje indeks
        ("AaA", {"a": [0, 1, 2]}),  # wielkie i małe litery to ta sama litera
        ("Żółw", {"ż": [0], "ó": [1], "ł": [2], "w": [3]}),  # polskie litery
        ("a1 b2!", {"a": [0], "b": [3]}),  # cyfry i interpunkcja pominięte
        ("kot", {"k": [0], "o": [1], "t": [2]}),
        ("", {}),  # pusty napis
        ("123 !?", {}),  # brak liter
    ],
)
def test_letter_positions(text, expected):
    call = f"letter_positions({text!r})"
    result = letter_positions(text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("text", [None, 42, ["a", "b"]])
def test_letter_positions_rejects_non_text(text):
    with pytest.raises(TypeError):
        letter_positions(text)


@pytest.mark.parametrize(
    ("matrix", "expected"),
    [
        ([[1, 2, 3], [4, 5, 6]], [[1, 4], [2, 5], [3, 6]]),
        ([[1, 4], [2, 5], [3, 6]], [[1, 2, 3], [4, 5, 6]]),  # i z powrotem
        ([[1, 2], [3, 4]], [[1, 3], [2, 4]]),  # macierz kwadratowa
        ([[1, 2, 3]], [[1], [2], [3]]),  # jeden wiersz
        ([[1], [2], [3]], [[1, 2, 3]]),  # jedna kolumna
        ([[7]], [[7]]),
        ([["a", "b"], ["c", "d"]], [["a", "c"], ["b", "d"]]),
        ([], []),  # pusta macierz
        ([[], []], []),  # wiersze bez kolumn
    ],
)
def test_transpose(matrix, expected):
    call = f"transpose({matrix!r})"
    result = transpose(matrix)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_transpose_leaves_input_unchanged():
    matrix = [[1, 2, 3], [4, 5, 6]]
    snapshot = copy.deepcopy(matrix)
    transpose(matrix)
    assert matrix == snapshot, f"transpose({snapshot!r}) nie może zmieniać macierzy, a zmieniło ją na {matrix!r}"


@pytest.mark.parametrize(
    "matrix",
    [
        [[1, 2], [3]],  # drugi wiersz krótszy
        [[1], [2, 3]],  # drugi wiersz dłuższy
        [[], [1]],
    ],
)
def test_transpose_rejects_ragged_rows(matrix):
    with pytest.raises(ValueError):
        transpose(matrix)


@pytest.mark.parametrize(
    "matrix",
    [
        None,
        "abc",
        [1, 2],  # lista liczb, a nie lista wierszy
        [[1, 2], (3, 4)],  # wiersz jako krotka
    ],
)
def test_transpose_rejects_wrong_types(matrix):
    with pytest.raises(TypeError):
        transpose(matrix)
