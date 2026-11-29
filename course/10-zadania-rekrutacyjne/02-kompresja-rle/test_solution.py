import pytest

from solution import rle_decode, rle_encode

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(("text", "expected"), [("aaabccdddd", "a3b1c2d4"), ("abc", "a1b1c1"), ("z" * 12, "z12")])
def test_example_encode(text, expected):
    result = rle_encode(text)
    assert result == expected, f"rle_encode({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(("encoded", "expected"), [("a3b1c2d4", "aaabccdddd"), ("z12", "z" * 12)])
def test_example_decode(encoded, expected):
    result = rle_decode(encoded)
    assert result == expected, f"rle_decode({encoded!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("aaabccdddd", "a3b1c2d4"),
        ("abc", "a1b1c1"),
        ("", ""),  # pusty napis
        ("a", "a1"),
        ("z" * 12, "z12"),  # licznik wielocyfrowy
        ("aabbaa", "a2b2a2"),  # te same znaki, ale nie obok siebie
        ("AAa", "A2a1"),  # wielkość liter ma znaczenie
        ("ąą  ", "ą2 2"),  # polskie znaki i spacje
    ],
)
def test_rle_encode(text, expected):
    result = rle_encode(text)
    assert result == expected, f"rle_encode({text!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("text", ["a3", "abc1", "2"])
def test_rle_encode_rejects_digits(text):
    with pytest.raises(ValueError):
        rle_encode(text)


@pytest.mark.parametrize(
    ("encoded", "expected"),
    [
        ("a3b1c2d4", "aaabccdddd"),
        ("z12", "z" * 12),
        ("", ""),
        ("a1", "a"),
        ("x100", "x" * 100),
        ("ą2 2", "ąą  "),
    ],
)
def test_rle_decode(encoded, expected):
    result = rle_decode(encoded)
    assert result == expected, f"rle_decode({encoded!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("encoded", ["3a", "ab2", "a", "a0", "12"])
def test_rle_decode_rejects_invalid_format(encoded):
    with pytest.raises(ValueError):
        rle_decode(encoded)


@pytest.mark.parametrize("value", [None, 42, ["a", "a"]])
def test_both_functions_reject_non_text(value):
    with pytest.raises(TypeError):
        rle_encode(value)
    with pytest.raises(TypeError):
        rle_decode(value)


@pytest.mark.parametrize("text", ["Mississippi", "aaabccdddd", "", "Zażółć gęślą jaźń", "     ", "x" * 25])
def test_round_trip(text):
    assert rle_decode(rle_encode(text)) == text, f"odkodowanie zakodowanego {text!r} powinno dać ten sam tekst"
