import pytest

from solution import Color


class BrandColor(Color):
    """Podklasa z testów — metody klasowe mają tworzyć obiekty tej klasy, a nie Color."""


def rgb(color):
    """Składowe koloru jako krotka (r, g, b)."""
    return (color.r, color.g, color.b)


@pytest.mark.parametrize("components", [(255, 136, 0), (0, 0, 0), (255, 255, 255), (18, 52, 86)])
def test_color_stores_components(components):
    result = rgb(Color(*components))
    call = f"c = Color{components!r}; (c.r, c.g, c.b)"
    assert result == components, f"{call} powinno zwrócić {components!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("components", [(256, 0, 0), (0, -1, 0), (0, 0, 300)])
def test_color_rejects_out_of_range(components):
    with pytest.raises(ValueError):
        Color(*components)


@pytest.mark.parametrize("components", [(1.5, 0, 0), ("255", 0, 0), (None, 0, 0), (0, True, 0), (0, 0, 128.0)])
def test_color_rejects_non_int(components):
    with pytest.raises(TypeError):
        Color(*components)


@pytest.mark.parametrize(
    ("components", "expected"),
    [
        ((255, 136, 0), "#ff8800"),
        ((0, 0, 0), "#000000"),
        ((255, 255, 255), "#ffffff"),
        ((1, 2, 3), "#010203"),  # zera na początku każdej pary
        ((16, 32, 171), "#1020ab"),
    ],
)
def test_to_hex(components, expected):
    result = Color(*components).to_hex()
    call = f"Color{components!r}.to_hex()"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("#ff8800", True),
        ("#FF8800", True),
        ("#Ff88aA", True),
        ("#000000", True),
        ("ff8800", False),  # bez #
        ("#ff880", False),  # za krótki
        ("#ff88000", False),  # za długi
        ("#gg8800", False),  # g to nie cyfra szesnastkowa
        ("#ff 800", False),
        ("#0x1234", False),  # int("0x1234", 16) by to przepuściło
        ("#-12345", False),
        ("", False),
        ("#", False),
        (None, False),  # nie-napisy: False, bez wyjątku
        (0xFF8800, False),
        (["#ff8800"], False),
    ],
)
def test_is_valid_hex(text, expected):
    result = Color.is_valid_hex(text)
    call = f"Color.is_valid_hex({text!r})"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_is_valid_hex_works_on_instance_too():
    result = Color(0, 0, 0).is_valid_hex("#abcdef")
    expected = True
    call = "Color(0, 0, 0).is_valid_hex('#abcdef')"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("#ff8800", (255, 136, 0)),
        ("#FFFFFF", (255, 255, 255)),
        ("#000000", (0, 0, 0)),
        ("#1a2b3c", (26, 43, 60)),
        ("#0A0b0C", (10, 11, 12)),
    ],
)
def test_from_hex(text, expected):
    color = Color.from_hex(text)
    result = rgb(color)
    call = f"c = Color.from_hex({text!r}); (c.r, c.g, c.b)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
    result = type(color).__name__
    call = f"type(Color.from_hex({text!r})).__name__"
    assert result == "Color", f"{call} powinno zwrócić 'Color', a zwróciło {result!r}"


@pytest.mark.parametrize("components", [(18, 52, 86), (0, 255, 1), (171, 205, 239)])
def test_from_hex_round_trip(components):
    result = rgb(Color.from_hex(Color(*components).to_hex()))
    call = f"c = Color.from_hex(Color{components!r}.to_hex()); (c.r, c.g, c.b)"
    assert result == components, f"{call} powinno zwrócić {components!r}, a zwróciło {result!r}"


def test_from_hex_then_to_hex_gives_lowercase():
    result = Color.from_hex("#ABCDEF").to_hex()
    call = "Color.from_hex('#ABCDEF').to_hex()"
    assert result == "#abcdef", f"{call} powinno zwrócić '#abcdef', a zwróciło {result!r}"


@pytest.mark.parametrize("text", ["ff8800", "#12345", "#zzzzzz", "", "#0x1234", "#ff 800"])
def test_from_hex_rejects_invalid_format(text):
    with pytest.raises(ValueError):
        Color.from_hex(text)


@pytest.mark.parametrize("text", [None, 0xFF8800, ["#ff8800"]])
def test_from_hex_rejects_non_string(text):
    with pytest.raises(TypeError):
        Color.from_hex(text)


@pytest.mark.parametrize("level", [0, 128, 255])
def test_gray(level):
    result = rgb(Color.gray(level))
    expected = (level, level, level)
    call = f"c = Color.gray({level!r}); (c.r, c.g, c.b)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("level", "error"), [(256, ValueError), (-1, ValueError), ("128", TypeError), (1.5, TypeError)])
def test_gray_validates_through_constructor(level, error):
    with pytest.raises(error):
        Color.gray(level)


def test_class_methods_create_subclass_instances():
    result = (type(BrandColor.from_hex("#ff8800")).__name__, type(BrandColor.gray(10)).__name__)
    expected = ("BrandColor", "BrandColor")
    call = "(type(BrandColor.from_hex('#ff8800')).__name__, type(BrandColor.gray(10)).__name__)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_subclass_from_hex_keeps_components():
    result = rgb(BrandColor.from_hex("#ff8800"))
    expected = (255, 136, 0)
    call = "c = BrandColor.from_hex('#ff8800'); (c.r, c.g, c.b)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
