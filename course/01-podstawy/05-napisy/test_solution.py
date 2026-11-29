import pytest

from solution import initials, is_palindrome, mask_card_number


@pytest.mark.parametrize(
    ("full_name", "expected"),
    [
        ("jan maria kowalski", "J.M.K."),
        ("Anna Nowak", "A.N."),
        ("  anna   nowak ", "A.N."),  # nadmiarowe spacje
        ("łukasz", "Ł."),  # polskie litery i jedno słowo
        ("", ""),  # pusty napis
        ("   ", ""),  # same spacje
    ],
)
def test_initials(full_name, expected):
    result = initials(full_name)
    assert result == expected, f"initials({full_name!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("full_name", [None, 123, ["Jan", "Kowalski"]])
def test_initials_rejects_non_text(full_name):
    with pytest.raises(TypeError):
        initials(full_name)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Kobyła ma mały bok", True),
        ("Igor łamał rogi", True),
        ("Zakopane na pokaz", True),
        ("Kajak.", True),  # interpunkcja się nie liczy
        ("Ala", True),  # wielkość liter się nie liczy
        ("12321", True),
        ("Python", False),
        ("ab", False),
        ("123", False),
        ("", True),  # pusty napis
        ("!!!", True),  # po odfiltrowaniu nic nie zostaje
    ],
)
def test_is_palindrome(text, expected):
    result = is_palindrome(text)
    assert result is expected, f"is_palindrome({text!r}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize("text", [None, 12321])
def test_is_palindrome_rejects_non_text(text):
    with pytest.raises(TypeError):
        is_palindrome(text)


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        ("1234 5678 9012 3456", "**** **** **** 3456"),
        ("1234-5678-9012-3456", "****-****-****-3456"),
        ("1234567890123456", "************3456"),
        ("0012 3456", "**** 3456"),  # zera na początku to też cyfry
        ("1234 5678 9012 345", "**** **** ***2 345"),  # cztery ostatnie cyfry rozdzielone spacją
        ("12345", "*2345"),
        ("12 34", "12 34"),  # dokładnie 4 cyfry — bez zmian
        ("123", "123"),
        ("", ""),
    ],
)
def test_mask_card_number(number, expected):
    result = mask_card_number(number)
    assert result == expected, (
        f"mask_card_number({number!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("number", [1234567890123456, None])
def test_mask_card_number_rejects_non_text(number):
    with pytest.raises(TypeError):
        mask_card_number(number)
