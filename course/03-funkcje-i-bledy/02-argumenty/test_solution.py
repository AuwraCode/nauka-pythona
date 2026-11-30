import pytest

from solution import add_tag, build_url, format_price

BASE = "https://sklep.pl"


def show_call(name, args, kwargs):
    """Zapis wywołania do komunikatu, np. build_url('https://sklep.pl', q='tv')."""
    parts = [repr(arg) for arg in args] + [f"{key}={value!r}" for key, value in kwargs.items()]
    return f"{name}({', '.join(parts)})"


@pytest.mark.parametrize(
    ("args", "kwargs", "expected"),
    [
        ((12.5,), {}, "12.50 zł"),  # same wartości domyślne
        ((12.5,), {"currency": "EUR"}, "12.50 EUR"),
        ((1999.9,), {"decimals": 0}, "2000 zł"),
        ((3,), {"currency": "$", "decimals": 1}, "3.0 $"),
        ((3,), {"decimals": 1, "currency": "$"}, "3.0 $"),  # kolejność nazwanych nie ma znaczenia
        ((2.3456,), {"decimals": 3}, "2.346 zł"),
        ((0,), {}, "0.00 zł"),
        ((-4.5,), {}, "-4.50 zł"),  # zwrot pieniędzy
    ],
)
def test_format_price(args, kwargs, expected):
    result = format_price(*args, **kwargs)
    call = show_call("format_price", args, kwargs)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("args", [(12.5, "EUR"), (12.5, "EUR", 2)])
def test_format_price_options_are_keyword_only(args):
    # Po gwiazdce w nagłówku currency i decimals można podać tylko z nazwą.
    with pytest.raises(TypeError):
        format_price(*args)


@pytest.mark.parametrize("amount", ["12.5", None, True])
def test_format_price_rejects_non_numbers(amount):
    with pytest.raises(TypeError):
        format_price(amount)


@pytest.mark.parametrize("decimals", [1.5, "2", None, True])
def test_format_price_rejects_non_int_decimals(decimals):
    with pytest.raises(TypeError):
        format_price(12.5, decimals=decimals)


def test_format_price_rejects_negative_decimals():
    with pytest.raises(ValueError):
        format_price(12.5, decimals=-1)


@pytest.mark.parametrize(
    ("args", "kwargs", "expected"),
    [
        ((BASE,), {}, "https://sklep.pl"),  # bez segmentów i parametrów
        ((BASE + "/",), {}, "https://sklep.pl"),  # ukośnik na końcu bazy znika
        ((BASE, "produkty", 42), {}, "https://sklep.pl/produkty/42"),  # int też jest segmentem
        ((BASE + "/", "/kategorie/", "/rtv/"), {}, "https://sklep.pl/kategorie/rtv"),
        ((BASE, "szukaj"), {"q": "laptop", "page": 2}, "https://sklep.pl/szukaj?q=laptop&page=2"),
        ((BASE,), {"sort": "cena", "q": "tv"}, "https://sklep.pl?sort=cena&q=tv"),  # kolejność jak w wywołaniu
        ((BASE, "szukaj"), {"q": "laptop", "sort": None}, "https://sklep.pl/szukaj?q=laptop"),  # None pomijamy
        ((BASE, "szukaj"), {"sort": None}, "https://sklep.pl/szukaj"),  # same None — bez znaku „?”
        ((BASE, "api", "v2", "users"), {"page": 1, "limit": 20}, "https://sklep.pl/api/v2/users?page=1&limit=20"),
    ],
)
def test_build_url(args, kwargs, expected):
    result = build_url(*args, **kwargs)
    call = show_call("build_url", args, kwargs)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("base", [None, 123, ["https://sklep.pl"]])
def test_build_url_rejects_non_text_base(base):
    with pytest.raises(TypeError):
        build_url(base, "produkty")


@pytest.mark.parametrize("base", ["", "/", "///"])
def test_build_url_rejects_empty_base(base):
    with pytest.raises(ValueError):
        build_url(base, "produkty")


@pytest.mark.parametrize("segment", [None, 4.5, True, ["produkty"]])
def test_build_url_rejects_bad_segment(segment):
    with pytest.raises(TypeError):
        build_url(BASE, "produkty", segment)


@pytest.mark.parametrize(
    ("tag", "expected"),
    [
        ("Python", ["python"]),
        ("  Data Science ", ["data science"]),  # spacje na brzegach znikają, w środku zostają
        ("SQL", ["sql"]),
    ],
)
def test_add_tag_creates_new_list(tag, expected):
    result = add_tag(tag)
    assert result == expected, f"add_tag({tag!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_add_tag_default_list_is_not_shared():
    # Pułapka mutowalnej wartości domyślnej: każde wywołanie bez tags dostaje NOWĄ listę.
    add_tag("python")
    add_tag("rust")
    result = add_tag("sql")
    assert result == ["sql"], f"add_tag('sql') powinno zwrócić ['sql'], a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("tag", "tags", "expected"),
    [
        ("SQL", ["python"], ["python", "sql"]),
        (" PYTHON", ["python", "sql"], ["python", "sql"]),  # duplikat — bez zmian
        ("go", [], ["go"]),  # pusta lista od wywołującego też jest listą do uzupełnienia
    ],
)
def test_add_tag_appends_to_given_list(tag, tags, expected):
    before = list(tags)  # kopia do komunikatu
    result = add_tag(tag, tags)
    assert result == expected, f"add_tag({tag!r}, {before!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    assert tags == expected, (
        f"tags po add_tag({tag!r}, tags={before!r}) powinno zwrócić {expected!r}, a zwróciło {tags!r}"
    )


@pytest.mark.parametrize("tag", [None, 42, ["python"]])
def test_add_tag_rejects_non_text(tag):
    with pytest.raises(TypeError):
        add_tag(tag)


@pytest.mark.parametrize("tag", ["", "   "])
def test_add_tag_rejects_empty_tag_and_keeps_list(tag):
    tags = ["python"]
    with pytest.raises(ValueError):
        add_tag(tag, tags)
    assert tags == ["python"], (
        f"tags po nieudanym add_tag({tag!r}, tags=['python']) powinno zwrócić ['python'], a zwróciło {tags!r}"
    )
