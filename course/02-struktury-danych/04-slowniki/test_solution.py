import pytest

from solution import count_words, invert, update_stock


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ala ma kota, a kot ma Alę.", {"ala": 1, "ma": 2, "kota": 1, "a": 1, "kot": 1, "alę": 1}),
        ("To TO to", {"to": 3}),  # wielkość liter się nie liczy
        ("Hej! Hej? hej...", {"hej": 3}),  # interpunkcja na brzegach znika
        ("  dużo   spacji  ", {"dużo": 1, "spacji": 1}),
        ("Tak ! tak", {"tak": 2}),  # samotny wykrzyknik to nie słowo
        ("x-men i x-men", {"x-men": 2, "i": 1}),  # myślnik w środku zostaje
        ("", {}),  # pusty tekst
        ("   ", {}),  # same spacje
        ("?! ...", {}),  # sama interpunkcja
    ],
)
def test_count_words(text, expected):
    call = f"count_words({text!r})"
    result = count_words(text)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("text", [None, 123, ["ala", "ma"]])
def test_count_words_rejects_non_text(text):
    with pytest.raises(TypeError):
        count_words(text)


@pytest.mark.parametrize(
    ("mapping", "expected"),
    [
        ({"pl": "Polska", "de": "Niemcy"}, {"Polska": "pl", "Niemcy": "de"}),
        ({1: "jeden", 2: "dwa"}, {"jeden": 1, "dwa": 2}),
        ({"a": 1}, {1: "a"}),
        ({"start": (0, 0), "meta": (5, 3)}, {(0, 0): "start", (5, 3): "meta"}),  # krotka może być kluczem
        ({}, {}),  # pusty słownik
    ],
)
def test_invert(mapping, expected):
    call = f"invert({mapping!r})"
    result = invert(mapping)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_invert_leaves_input_unchanged():
    mapping = {"pl": "Polska", "de": "Niemcy"}
    invert(mapping)
    assert mapping == {"pl": "Polska", "de": "Niemcy"}, (
        f"invert({{'pl': 'Polska', 'de': 'Niemcy'}}) nie może zmieniać słownika wejściowego, a zmieniło go na {mapping!r}"
    )


@pytest.mark.parametrize(
    "mapping",
    [
        {"a": 1, "b": 1},  # dwa klucze, ta sama wartość
        {"pl": "PL", "Pl": "PL", "de": "DE"},
    ],
)
def test_invert_rejects_duplicate_values(mapping):
    with pytest.raises(ValueError):
        invert(mapping)


@pytest.mark.parametrize(
    "mapping",
    [
        None,
        [("pl", "Polska")],  # lista par to nie słownik
        {"a": [1, 2]},  # lista nie może być kluczem — TypeError zgłosi Python
    ],
)
def test_invert_rejects_wrong_types(mapping):
    with pytest.raises(TypeError):
        invert(mapping)


@pytest.mark.parametrize(
    ("stock", "changes", "expected"),
    [
        ({"jabłka": 5, "gruszki": 2}, {"jabłka": 3, "śliwki": 10}, {"jabłka": 8, "gruszki": 2, "śliwki": 10}),
        ({"jabłka": 5}, {"jabłka": -2}, {"jabłka": 3}),  # sprzedaż
        ({"jabłka": 5, "gruszki": 2}, {"jabłka": -5}, {"gruszki": 2}),  # stan 0 — produkt znika
        ({"a": 1, "b": 1}, {"a": -1, "b": -1}, {}),  # wszystko wyprzedane
        ({"a": 2}, {"a": 0}, {"a": 2}),  # zmiana o 0
        ({}, {"x": 0}, {}),  # nowy produkt w ilości 0 nie trafia do wyniku
        ({}, {"a": 3}, {"a": 3}),  # pusty magazyn
        ({"a": 1}, {}, {"a": 1}),  # brak zmian
        ({}, {}, {}),
    ],
)
def test_update_stock(stock, changes, expected):
    call = f"update_stock({stock!r}, {changes!r})"
    result = update_stock(stock, changes)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_update_stock_leaves_inputs_unchanged():
    stock = {"jabłka": 5, "gruszki": 2}
    changes = {"jabłka": -5, "śliwki": 10}
    update_stock(stock, changes)
    assert stock == {"jabłka": 5, "gruszki": 2}, (
        f"update_stock nie może zmieniać słownika stock, a zmieniło go na {stock!r}"
    )
    assert changes == {"jabłka": -5, "śliwki": 10}, (
        f"update_stock nie może zmieniać słownika changes, a zmieniło go na {changes!r}"
    )


def test_update_stock_returns_new_dict():
    stock = {"a": 1}
    expected = {"a": 1}
    result = update_stock(stock, {})
    assert result == expected, f"update_stock({{'a': 1}}, {{}}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    assert result is not stock, "update_stock({'a': 1}, {}) powinno zwrócić nowy słownik, a zwróciło ten sam, który dostało"


@pytest.mark.parametrize(
    ("stock", "changes"),
    [
        ({"a": 2}, {"a": -3}),  # sprzedaż większa niż stan
        ({}, {"a": -1}),  # sprzedaż produktu, którego nie ma
    ],
)
def test_update_stock_rejects_negative_result(stock, changes):
    with pytest.raises(ValueError):
        update_stock(stock, changes)


def test_update_stock_leaves_stock_unchanged_on_error():
    stock = {"a": 5, "b": 1}
    with pytest.raises(ValueError):
        update_stock(stock, {"a": -2, "b": -5})  # "a" jest w porządku, dopiero "b" zgłasza błąd
    assert stock == {"a": 5, "b": 1}, (
        f"po błędzie stock powinien zostać bez zmian, a wygląda tak: {stock!r}"
    )


@pytest.mark.parametrize(
    ("stock", "changes"),
    [
        (None, {}),
        ({}, None),
        ([("a", 1)], {}),
        ({"a": 1}, [("a", 1)]),
    ],
)
def test_update_stock_rejects_non_dicts(stock, changes):
    with pytest.raises(TypeError):
        update_stock(stock, changes)
