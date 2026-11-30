import csv

import pytest

from solution import read_sales, summarize, write_report

SALES_CSV = (
    "product,quantity,price\n"
    "Chleb,2,4.50\n"
    '"Ser żółty, plastry",1,7.99\n'  # przecinek w nazwie — pole w cudzysłowie
    "  Bułka  ,4,0.50\n"  # spacje wokół nazwy
    "Chleb,1,4.50\n"
    '"Sok ""Tymbark""",2,3.49\n'  # cudzysłów w nazwie zapisuje się podwójnie
    "Masło,3,6.20\n"
)

SALES = [
    {"product": "Chleb", "quantity": 2, "price": 4.5},
    {"product": "Ser żółty, plastry", "quantity": 1, "price": 7.99},
    {"product": "Bułka", "quantity": 4, "price": 0.5},
    {"product": "Chleb", "quantity": 1, "price": 4.5},
    {"product": 'Sok "Tymbark"', "quantity": 2, "price": 3.49},
    {"product": "Masło", "quantity": 3, "price": 6.2},
]


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def read_created(path, call):
    """Czyta plik zapisany przez funkcję — najpierw sprawdza, czy w ogóle powstał."""
    created = path.exists()
    assert created == True, f"exists() po {call} powinno zwrócić True, a zwróciło {created!r}"
    return path.read_text(encoding="utf-8")


# --- read_sales -------------------------------------------------------------


def test_read_sales(tmp_path):
    path = write(tmp_path / "sprzedaz.csv", SALES_CSV)
    result = read_sales(path)
    assert result == SALES, f"read_sales('sprzedaz.csv') powinno zwrócić {SALES!r}, a zwróciło {result!r}"


def test_read_sales_converts_types(tmp_path):
    path = write(tmp_path / "sprzedaz.csv", "product,quantity,price\nChleb,2,4.50\n")
    sales = read_sales(path)
    expected_sales = [{"product": "Chleb", "quantity": 2, "price": 4.5}]
    assert sales == expected_sales, f"read_sales('sprzedaz.csv') powinno zwrócić {expected_sales!r}, a zwróciło {sales!r}"
    # 2 == 2.0 w Pythonie, więc typy sprawdzamy osobno
    result = (type(sales[0]["quantity"]).__name__, type(sales[0]["price"]).__name__)
    expected = ("int", "float")
    assert result == expected, (
        f"(type(quantity).__name__, type(price).__name__) dla read_sales('sprzedaz.csv')[0] powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("text", "delimiter", "expected"),
    [
        (  # eksport z polskiego Excela: średniki i przecinek dziesiętny; dodatkowa kolumna jest pomijana
            "product;quantity;price;category\nChleb;2;4,50;pieczywo\nMasło;1;6,20;nabiał\n",
            ";",
            [{"product": "Chleb", "quantity": 2, "price": 4.5}, {"product": "Masło", "quantity": 1, "price": 6.2}],
        ),
        (  # inna kolejność kolumn
            "price,product,quantity\n2.5,Jabłko,3\n",
            ",",
            [{"product": "Jabłko", "quantity": 3, "price": 2.5}],
        ),
        ("product,quantity,price\n", ",", []),  # sam nagłówek
        ("", ",", []),  # pusty plik
    ],
    ids=["semicolon-excel", "column-order", "header-only", "empty-file"],
)
def test_read_sales_variants(tmp_path, text, delimiter, expected):
    path = write(tmp_path / "dane.csv", text)
    result = read_sales(path, delimiter)
    assert result == expected, f"read_sales('dane.csv', {delimiter!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "text",
    [
        "product,price\nChleb,4.50\n",  # brak kolumny quantity
        "produkt,ilosc,cena\nChleb,2,4.50\n",  # inne nazwy kolumn
        "Chleb,2,4.50\n",  # brak nagłówka — pierwszy wiersz udaje nagłówek
    ],
    ids=["missing-quantity", "other-names", "no-header"],
)
def test_read_sales_rejects_missing_columns(tmp_path, text):
    path = write(tmp_path / "dane.csv", text)
    with pytest.raises(ValueError):
        read_sales(path)


@pytest.mark.parametrize("row", ["Chleb,dwa,4.50", "Chleb,2,cztery", "Chleb,2.5,4.50", "Chleb,,4.50"])
def test_read_sales_rejects_bad_numbers(tmp_path, row):
    path = write(tmp_path / "dane.csv", f"product,quantity,price\n{row}\n")
    with pytest.raises(ValueError):
        read_sales(path)


def test_read_sales_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_sales(tmp_path / "nie-ma-mnie.csv")


@pytest.mark.parametrize("path", ["sprzedaz.csv", None])
def test_read_sales_rejects_non_path(path):
    with pytest.raises(TypeError):
        read_sales(path)


# --- summarize --------------------------------------------------------------


def test_summarize():
    expected = [
        ("Masło", 3, 18.6),
        ("Chleb", 3, 13.5),  # dwa wiersze Chleba zsumowane
        ("Ser żółty, plastry", 1, 7.99),
        ('Sok "Tymbark"', 2, 6.98),
        ("Bułka", 4, 2.0),
    ]
    result = summarize(SALES)
    assert result == expected, f"summarize(<dane z sprzedaz.csv>) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("sales", "expected"),
    [
        (  # remis w przychodzie -> alfabetycznie
            [{"product": "Jajko", "quantity": 2, "price": 1.0}, {"product": "Bułka", "quantity": 4, "price": 0.5}],
            [("Bułka", 4, 2.0), ("Jajko", 2, 2.0)],
        ),
        (  # 3 * 0.1 to 0.30000000000000004 — po zaokrągleniu 0.3
            [{"product": "Cukierek", "quantity": 3, "price": 0.1}, {"product": "Woda", "quantity": 7, "price": 1.15}],
            [("Woda", 7, 8.05), ("Cukierek", 3, 0.3)],
        ),
        ([{"product": "Chleb", "quantity": 1, "price": 4.5}], [("Chleb", 1, 4.5)]),
        ([], []),
    ],
    ids=["tie-by-name", "rounding", "single", "empty"],
)
def test_summarize_cases(sales, expected):
    result = summarize(sales)
    assert result == expected, f"summarize({sales!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_summarize_rejects_none():
    with pytest.raises(TypeError):
        summarize(None)


# --- write_report -----------------------------------------------------------

REPORT = (
    "product,quantity,revenue\n"
    "Masło,3,18.60\n"
    "Chleb,3,13.50\n"
    '"Ser żółty, plastry",1,7.99\n'
    '"Sok ""Tymbark""",2,6.98\n'
    "Bułka,4,2.00\n"
)


def test_write_report(tmp_path):
    path = tmp_path / "raport.csv"
    count = write_report(path, SALES)
    assert count == 5, f"write_report('raport.csv', <dane z sprzedaz.csv>) powinno zwrócić 5, a zwróciło {count!r}"
    result = read_created(path, "write_report('raport.csv', <dane z sprzedaz.csv>)")
    assert result == REPORT, f"read_text() po write_report('raport.csv', <dane z sprzedaz.csv>) powinno zwrócić {REPORT!r}, a zwróciło {result!r}"


def test_write_report_can_be_read_back_with_csv(tmp_path):
    path = tmp_path / "raport.csv"
    write_report(path, SALES)
    read_created(path, "write_report('raport.csv', <dane z sprzedaz.csv>)")
    with open(path, encoding="utf-8", newline="") as file:
        result = list(csv.DictReader(file))[2]
    expected = {"product": "Ser żółty, plastry", "quantity": "1", "revenue": "7.99"}
    assert result == expected, f"trzeci wiersz raportu po csv.DictReader powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_write_report_empty_sales(tmp_path):
    path = tmp_path / "raport.csv"
    count = write_report(path, [])
    assert count == 0, f"write_report('raport.csv', []) powinno zwrócić 0, a zwróciło {count!r}"
    expected = "product,quantity,revenue\n"
    result = read_created(path, "write_report('raport.csv', [])")
    assert result == expected, f"read_text() po write_report('raport.csv', []) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_write_report_overwrites_file(tmp_path):
    path = write(tmp_path / "raport.csv", "stary raport\n")
    write_report(path, [{"product": "Chleb", "quantity": 1, "price": 4.5}])
    expected = "product,quantity,revenue\nChleb,1,4.50\n"
    result = path.read_text(encoding="utf-8")
    assert result == expected, f"read_text() po write_report powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_read_then_write_report(tmp_path):
    source = write(tmp_path / "sprzedaz.csv", SALES_CSV)
    target = tmp_path / "raport.csv"
    write_report(target, read_sales(source))
    result = read_created(target, "write_report('raport.csv', read_sales('sprzedaz.csv'))")
    assert result == REPORT, f"read_text() po write_report(..., read_sales(...)) powinno zwrócić {REPORT!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("path", ["raport.csv", None])
def test_write_report_rejects_non_path(tmp_path, monkeypatch, path):
    monkeypatch.chdir(tmp_path)  # gdyby funkcja jednak coś zapisała, trafi to do katalogu tymczasowego
    with pytest.raises(TypeError):
        write_report(path, SALES)
