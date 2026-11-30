import pytest

from solution import index_words, missing_tiles, moving_average, summarize


@pytest.mark.parametrize(
    ("word", "tiles", "expected"),
    [
        ("banan", "nab", {"a": 1, "n": 1}),
        ("kajak", "jak", {"k": 1, "a": 1}),
        ("kot", "tokarka", {}),  # wszystkiego wystarczy
        ("Kot", "KTO", {}),  # wielkość liter się nie liczy
        ("ala ma kota", "", {"a": 4, "l": 1, "m": 1, "k": 1, "o": 1, "t": 1}),  # spacje pomijamy
        ("aaa", "a a", {"a": 1}),
        ("zażółć", "zaz", {"ż": 1, "ó": 1, "ł": 1, "ć": 1}),  # polskie litery
        ("", "abc", {}),  # pusty wyraz
    ],
)
def test_missing_tiles(word, tiles, expected):
    call = f"missing_tiles({word!r}, {tiles!r})"
    result = missing_tiles(word, tiles)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("word", "tiles"),
    [(None, "abc"), ("abc", None), (123, "abc"), ("abc", ["a", "b", "c"])],
)
def test_missing_tiles_rejects_non_text(word, tiles):
    with pytest.raises(TypeError):
        missing_tiles(word, tiles)


@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        (
            ["Ala ma kota", "kot ma Alę", "ma ma"],
            {"ala": [1], "ma": [1, 2, 3], "kota": [1], "kot": [2], "alę": [2]},
        ),
        (["Raz dwa", "dwa trzy", "TRZY raz"], {"raz": [1, 3], "dwa": [1, 2], "trzy": [2, 3]}),
        (["echo echo echo"], {"echo": [1]}),  # numer linii tylko raz
        (["", "  ", "słowo"], {"słowo": [3]}),  # puste linie też mają swoje numery
        (["", ""], {}),
        ([], {}),  # brak linii
    ],
)
def test_index_words(lines, expected):
    call = f"index_words({lines!r})"
    result = index_words(lines)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_index_words_returns_plain_dict():
    result = index_words(["ala ma kota"])
    expected = {"ala": [1], "ma": [1], "kota": [1]}
    assert result == expected, f"index_words(['ala ma kota']) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    # defaultdict po cichu utworzyłby brakujący klucz — zwykły słownik zgłasza KeyError.
    with pytest.raises(KeyError):
        result["pies"]


def test_index_words_leaves_input_unchanged():
    lines = ["Ala ma kota", "kot ma Alę"]
    index_words(lines)
    assert lines == ["Ala ma kota", "kot ma Alę"], (
        f"index_words nie może zmieniać listy wejściowej, a zmieniło ją na {lines!r}"
    )


@pytest.mark.parametrize("lines", [None, "Ala ma kota", ["ala", None], [["ala", "ma"]]])
def test_index_words_rejects_wrong_types(lines):
    with pytest.raises(TypeError):
        index_words(lines)


@pytest.mark.parametrize(
    ("values", "window", "expected"),
    [
        ([1, 2, 3, 4, 5], 3, [2.0, 3.0, 4.0]),
        ([1, 2, 3, 4], 2, [1.5, 2.5, 3.5]),
        ([10, 20], 1, [10.0, 20.0]),  # okno 1 — każda wartość osobno
        ([1, 2, 3], 3, [2.0]),  # okno równe długości listy
        ([1, 2], 5, []),  # okno dłuższe niż lista
        ([5, -5, 5, -5], 2, [0.0, 0.0, 0.0]),
        ([0.1, 0.2, 0.3], 2, [0.15, 0.25]),  # floaty
        ([], 2, []),  # pusta lista
    ],
)
def test_moving_average(values, window, expected):
    call = f"moving_average({values!r}, {window!r})"
    result = moving_average(values, window)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_moving_average_leaves_input_unchanged():
    values = [1, 2, 3, 4, 5]
    moving_average(values, 3)
    assert values == [1, 2, 3, 4, 5], (
        f"moving_average nie może zmieniać listy wejściowej, a zmieniło ją na {values!r}"
    )


@pytest.mark.parametrize("window", [0, -1])
def test_moving_average_rejects_window_below_one(window):
    with pytest.raises(ValueError):
        moving_average([1, 2, 3], window)


@pytest.mark.parametrize(
    ("values", "window"),
    [([1, 2, 3], 2.5), ([1, 2, 3], None), ([1, 2, 3], "2"), (None, 2), ("12345", 2)],
)
def test_moving_average_rejects_wrong_types(values, window):
    with pytest.raises(TypeError):
        moving_average(values, window)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([3, 1, 2], (1, 3, 2.0)),
        ([5], (5, 5, 5.0)),  # jeden element
        ([-2, 4], (-2, 4, 1.0)),
        ([0, 100, 50, 25], (0, 100, 43.75)),
        ([1.5, 2.5, 3.5, 0.5], (0.5, 3.5, 2.0)),  # floaty
    ],
)
def test_summarize(values, expected):
    call = f"summarize({values!r})"
    result = summarize(values)
    assert result == pytest.approx(expected), f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_summarize_returns_named_fields():
    result = summarize([4, 8, 6])
    expected_fields = ("minimum", "maximum", "mean")
    fields = getattr(result, "_fields", None)  # zwykła krotka albo lista nie ma _fields
    assert fields == expected_fields, (
        f"summarize([4, 8, 6])._fields powinno zwrócić {expected_fields!r}, a zwróciło {fields!r}"
    )
    assert result.minimum == 4, f"summarize([4, 8, 6]).minimum powinno zwrócić 4, a zwróciło {result.minimum!r}"
    assert result.maximum == 8, f"summarize([4, 8, 6]).maximum powinno zwrócić 8, a zwróciło {result.maximum!r}"
    assert result.mean == pytest.approx(6.0), (
        f"summarize([4, 8, 6]).mean powinno zwrócić 6.0, a zwróciło {result.mean!r}"
    )


def test_summarize_rejects_empty_list():
    with pytest.raises(ValueError):
        summarize([])


@pytest.mark.parametrize("values", [None, "123", 5])
def test_summarize_rejects_non_list(values):
    with pytest.raises(TypeError):
        summarize(values)
