import pytest

from solution import count_words, top_words

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(("text", "expected"), [("Kot, kot i KOT!", {"kot": 3, "i": 1}), ("R2D2", {"r": 1, "d": 1})])
def test_example_count_words(text, expected):
    result = count_words(text)
    assert result == expected, f"count_words({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(
    ("text", "k", "expected"),
    [("kot pies kot ryba pies kot", 2, [("kot", 3), ("pies", 2)]), ("b a c b a", 2, [("a", 2), ("b", 2)])],
)
def test_example_top_words(text, k, expected):
    result = top_words(text, k)
    assert result == expected, f"top_words({text!r}, {k!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", {}),
        ("   ,.!", {}),  # same separatory
        ("snake_case", {"snake": 1, "case": 1}),  # podkreślnik nie jest literą
        ("Zażółć gęślą jaźń. ZAŻÓŁĆ!", {"zażółć": 2, "gęślą": 1, "jaźń": 1}),
        ("nowa-linia\ni\ttab", {"nowa": 1, "linia": 1, "i": 1, "tab": 1}),
        (
            "Być albo nie być, oto jest pytanie.",
            {"być": 2, "albo": 1, "nie": 1, "oto": 1, "jest": 1, "pytanie": 1},
        ),
    ],
)
def test_count_words(text, expected):
    result = count_words(text)
    assert result == expected, f"count_words({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("text", "k", "expected"),
    [
        ("a b c", 0, []),
        ("a b c", 10, [("a", 1), ("b", 1), ("c", 1)]),  # mniej słów niż k
        ("", 3, []),
        ("z y x z y x w", 3, [("x", 2), ("y", 2), ("z", 2)]),  # remisy rosnąco
        ("a b c", 2, [("a", 1), ("b", 1)]),  # k przecina remis
        ("Ala ala ALA kot", 1, [("ala", 3)]),  # wielkość liter bez znaczenia
        ("Być albo nie być, oto jest pytanie.", 3, [("być", 2), ("albo", 1), ("jest", 1)]),
    ],
)
def test_top_words(text, k, expected):
    result = top_words(text, k)
    assert result == expected, f"top_words({text!r}, {k!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_top_words_long_text():
    text = "kot " * 300 + "pies " * 200 + "ryba " * 100 + "żaba"
    expected = [("kot", 300), ("pies", 200)]
    result = top_words(text, 2)
    assert result == expected, (
        f'top_words("kot " * 300 + "pies " * 200 + "ryba " * 100 + "żaba", 2) '
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_top_words_rejects_negative_k():
    with pytest.raises(ValueError):
        top_words("kot pies", -1)


@pytest.mark.parametrize("text", [None, 123, ["kot"]])
def test_both_functions_reject_non_text(text):
    with pytest.raises(TypeError):
        count_words(text)
    with pytest.raises(TypeError):
        top_words(text, 2)


@pytest.mark.parametrize("k", ["2", None, 2.5])
def test_top_words_rejects_non_integer_k(k):
    with pytest.raises(TypeError):
        top_words("kot pies kot", k)
