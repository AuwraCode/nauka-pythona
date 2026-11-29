import pytest

from solution import format_pln, gross_price, parse_amount, receipt_line


@pytest.mark.parametrize(
    ("net", "vat_rate", "expected"),
    [
        (100, 0.23, 123.0),
        (10, 0.08, 10.8),
        (9.99, 0.23, 12.29),  # 12.2877 po zaokrągleniu
        (1234.56, 0.08, 1333.32),  # 1333.3248 po zaokrągleniu
        (19.99, 0, 19.99),  # stawka 0%
        (0, 0.23, 0.0),  # darmowy produkt
    ],
)
def test_gross_price(net, vat_rate, expected):
    result = gross_price(net, vat_rate)
    assert result == pytest.approx(expected), (
        f"gross_price({net!r}, {vat_rate!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("net", ["100", None])
def test_gross_price_rejects_non_numbers(net):
    with pytest.raises(TypeError):
        gross_price(net, 0.23)


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (12.5, "12.50 zł"),
        (7, "7.00 zł"),  # int też jest liczbą
        (0, "0.00 zł"),
        (1234.567, "1234.57 zł"),
        (-3.5, "-3.50 zł"),  # zwrot pieniędzy
    ],
)
def test_format_pln(amount, expected):
    result = format_pln(amount)
    assert result == expected, (
        f"format_pln({amount!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("amount", ["12.5", None, [12.5]])
def test_format_pln_rejects_non_numbers(amount):
    with pytest.raises(TypeError):
        format_pln(amount)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("12.50", 12.5),
        ("12,50", 12.5),  # polski przecinek
        (" 7 ", 7.0),  # spacje na brzegach
        ("0", 0.0),
        ("-3,5", -3.5),
        ("1000", 1000.0),
    ],
)
def test_parse_amount(text, expected):
    result = parse_amount(text)
    assert isinstance(result, float), (
        f"parse_amount({text!r}) powinno zwrócić float, a zwróciło {type(result).__name__}"
    )
    assert result == pytest.approx(expected), (
        f"parse_amount({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("text", [None, 12.5, 7])
def test_parse_amount_rejects_non_text(text):
    with pytest.raises(TypeError):
        parse_amount(text)


@pytest.mark.parametrize("text", ["abc", "", "12 zł"])
def test_parse_amount_rejects_invalid_text(text):
    with pytest.raises(ValueError):
        parse_amount(text)


@pytest.mark.parametrize(
    ("name", "net", "vat_rate", "expected"),
    [
        ("Chleb", 5, 0.23, "Chleb: 6.15 zł"),
        ("Mleko", 3.2, 0.05, "Mleko: 3.36 zł"),
        ("Woda", 2, 0, "Woda: 2.00 zł"),
    ],
)
def test_receipt_line(name, net, vat_rate, expected):
    result = receipt_line(name, net, vat_rate)
    assert result == expected, (
        f"receipt_line({name!r}, {net!r}, {vat_rate!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_receipt_line_rejects_text_price():
    with pytest.raises(TypeError):
        receipt_line("Chleb", "5", 0.23)
