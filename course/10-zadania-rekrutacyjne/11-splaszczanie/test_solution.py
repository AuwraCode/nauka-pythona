import pytest

from solution import flatten_dict, flatten_list

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.

USER = {"id": 7, "adres": {"miasto": "Kraków", "geo": {"lat": 50.06, "lon": 19.94}}}
FLAT_USER = {"id": 7, "adres.miasto": "Kraków", "adres.geo.lat": 50.06, "adres.geo.lon": 19.94}


@pytest.mark.public
@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([1, [2, [3, [4]], 5]], [1, 2, 3, 4, 5]),
        ([(1, 2), "ab", [{"x": 1}]], [(1, 2), "ab", {"x": 1}]),
        ([[], [[]], 1], [1]),
    ],
)
def test_example_flatten_list(items, expected):
    result = flatten_list(items)
    assert result == expected, f"flatten_list({items!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(
    ("data", "expected"),
    [(USER, FLAT_USER), ({"tagi": ["a", "b"]}, {"tagi": ["a", "b"]}), ({"a": {}, "b": 1}, {"b": 1})],
)
def test_example_flatten_dict(data, expected):
    result = flatten_dict(data)
    assert result == expected, f"flatten_dict({data!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_flatten_dict_with_separator():
    data = {"a": {"b": 1}}
    expected = {"a_b": 1}
    result = flatten_dict(data, sep="_")
    assert result == expected, f"flatten_dict({data!r}, sep='_') powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([], []),
        ([1, 2, 3], [1, 2, 3]),  # lista już płaska
        ([[1, 2], [3, [4, [5, [6]]]]], [1, 2, 3, 4, 5, 6]),
        ([[[[[]]]]], []),
        ([[1], 2, [[3], 4]], [1, 2, 3, 4]),
        (["ab", ["cd"]], ["ab", "cd"]),  # napisów nie rozbijamy na znaki
        ([(1, [2])], [(1, [2])]),  # krotka zostaje w całości, razem z listą w środku
        ([None, [None]], [None, None]),
    ],
)
def test_flatten_list(items, expected):
    result = flatten_list(items)
    assert result == expected, f"flatten_list({items!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_flatten_list_deep_nesting():
    nested = [0]
    for number in range(1, 101):
        nested = [nested, number]  # [[[[0], 1], 2], ...] — 100 poziomów
    expected = list(range(101))
    result = flatten_list(nested)
    assert result == expected, (
        f"flatten_list(<lista zagnieżdżona na 100 poziomów>) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_flatten_list_many_elements():
    items = [[number, [number + 1]] for number in range(0, 1000, 2)]
    expected = list(range(1000))
    result = flatten_list(items)
    assert result == expected, (
        f"flatten_list([[i, [i + 1]] for i in range(0, 1000, 2)]) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_flatten_list_does_not_change_input():
    items = [1, [2, [3]]]
    expected = [1, [2, [3]]]
    flatten_list(items)
    result = items
    assert result == expected, (
        f"items po wywołaniu flatten_list(items) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("items", [None, "abc", (1, 2), {"a": 1}])
def test_flatten_list_rejects_non_list(items):
    with pytest.raises(TypeError):
        flatten_list(items)


@pytest.mark.parametrize(
    ("data", "sep", "expected"),
    [
        ({}, ".", {}),
        ({"a": 1, "b": 2}, ".", {"a": 1, "b": 2}),  # słownik już płaski
        ({"a": {"b": {"c": {"d": 1}}}, "e": 2}, ".", {"a.b.c.d": 1, "e": 2}),
        ({"x": [{"y": 1}]}, ".", {"x": [{"y": 1}]}),  # słowniki w liście zostają bez zmian
        ({"a": None, "b": {"c": None}}, ".", {"a": None, "b.c": None}),
        ({"a": {"b": 1, "c": {}}, "d": {}}, ".", {"a.b": 1}),  # puste słowniki znikają
        ({"a": {"b": 1}, "c": {"d": 2}}, "/", {"a/b": 1, "c/d": 2}),
        ({"a.b": 1, "a": {"b": 2}}, "_", {"a.b": 1, "a_b": 2}),  # z innym separatorem nie ma konfliktu
        ({"a": 1, "a.b": 2}, ".", {"a": 1, "a.b": 2}),  # różne klucze — to nie konflikt
    ],
)
def test_flatten_dict(data, sep, expected):
    result = flatten_dict(data, sep=sep)
    assert result == expected, (
        f"flatten_dict({data!r}, sep={sep!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_flatten_dict_deep_nesting():
    data = 1
    for _ in range(50):
        data = {"a": data}  # {"a": {"a": ... {"a": 1}}} — 50 poziomów
    expected = {".".join(["a"] * 50): 1}
    result = flatten_dict(data)
    assert result == expected, (
        f"flatten_dict(<słownik zagnieżdżony na 50 poziomów>) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_flatten_dict_many_keys():
    data = {f"k{number}": {"v": number} for number in range(500)}
    expected = {f"k{number}.v": number for number in range(500)}
    result = flatten_dict(data)
    assert result == expected, (
        f'flatten_dict({{f"k{{i}}": {{"v": i}} for i in range(500)}}) powinno zwrócić {expected!r}, a zwróciło {result!r}'
    )


def test_flatten_dict_does_not_change_input():
    data = {"a": {"b": 1}}
    expected = {"a": {"b": 1}}
    flatten_dict(data)
    result = data
    assert result == expected, f"data po wywołaniu flatten_dict(data) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "data",
    [{"a.b": 1, "a": {"b": 2}}, {"a": {"b": 2}, "a.b": 1}, {"a.b": {"c": 1}, "a": {"b": {"c": 2}}}],
)
def test_flatten_dict_rejects_key_conflict(data):
    with pytest.raises(ValueError):
        flatten_dict(data)


@pytest.mark.parametrize("data", [None, [("a", 1)], "a"])
def test_flatten_dict_rejects_non_dict(data):
    with pytest.raises(TypeError):
        flatten_dict(data)
