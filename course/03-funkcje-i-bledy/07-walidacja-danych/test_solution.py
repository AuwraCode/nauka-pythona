import pytest

from solution import ValidationError, validate_age, validate_email, validate_registration, validate_username


def check_error(func, value, error, expected_message):
    """Sprawdza typ wyjątku i dokładną treść komunikatu."""
    with pytest.raises(error) as exc_info:
        func(value)
    message = str(exc_info.value)
    assert message == expected_message, (
        f"str(błąd) z {func.__name__}({value!r}) powinno zwrócić {expected_message!r}, a zwróciło {message!r}"
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("ala_kot", "ala_kot"),
        ("  Ala_Kot  ", "ala_kot"),  # spacje na brzegach i wielkie litery znikają
        ("abc", "abc"),  # minimalna długość
        ("a" * 20, "a" * 20),  # maksymalna długość
        ("user123", "user123"),
    ],
)
def test_validate_username(value, expected):
    result = validate_username(value)
    assert result == expected, f"validate_username({value!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("value", "error", "expected_message"),
    [
        (None, TypeError, "username: oczekiwano napisu, otrzymano NoneType"),
        (123, TypeError, "username: oczekiwano napisu, otrzymano int"),
        (True, TypeError, "username: oczekiwano napisu, otrzymano bool"),
        ("ab", ValueError, "username: długość musi wynosić od 3 do 20 znaków, otrzymano 2"),
        ("a" * 21, ValueError, "username: długość musi wynosić od 3 do 20 znaków, otrzymano 21"),
        ("", ValueError, "username: długość musi wynosić od 3 do 20 znaków, otrzymano 0"),
        ("   ", ValueError, "username: długość musi wynosić od 3 do 20 znaków, otrzymano 0"),  # same spacje
        ("1abc", ValueError, "username: musi zaczynać się od litery a-z, otrzymano '1abc'"),
        ("_ala", ValueError, "username: musi zaczynać się od litery a-z, otrzymano '_ala'"),
        ("łukasz", ValueError, "username: musi zaczynać się od litery a-z, otrzymano 'łukasz'"),
        ("ala-kot", ValueError, "username: dozwolone są tylko litery a-z, cyfry i _, otrzymano 'ala-kot'"),
        ("Ala Kot", ValueError, "username: dozwolone są tylko litery a-z, cyfry i _, otrzymano 'ala kot'"),
        ("kłos", ValueError, "username: dozwolone są tylko litery a-z, cyfry i _, otrzymano 'kłos'"),
    ],
)
def test_validate_username_errors(value, error, expected_message):
    check_error(validate_username, value, error, expected_message)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("ala@example.com", "ala@example.com"),
        ("  Ala.Nowak@Firma.PL ", "ala.nowak@firma.pl"),
        ("a@b.co", "a@b.co"),
    ],
)
def test_validate_email(value, expected):
    result = validate_email(value)
    assert result == expected, f"validate_email({value!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("value", "error", "expected_message"),
    [
        (None, TypeError, "email: oczekiwano napisu, otrzymano NoneType"),
        (123, TypeError, "email: oczekiwano napisu, otrzymano int"),
        ("ala.example.com", ValueError, "email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'ala.example.com'"),
        (
            "ala@@example.com",
            ValueError,
            "email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'ala@@example.com'",
        ),
        ("a@b@c.pl", ValueError, "email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'a@b@c.pl'"),
        ("@example.com", ValueError, "email: oczekiwano adresu w postaci nazwa@domena, otrzymano '@example.com'"),
        ("ala@", ValueError, "email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'ala@'"),
        ("", ValueError, "email: oczekiwano adresu w postaci nazwa@domena, otrzymano ''"),
        ("ala@example", ValueError, "email: domena musi zawierać kropkę, ale nie na brzegu, otrzymano 'ala@example'"),
        ("ala@.com", ValueError, "email: domena musi zawierać kropkę, ale nie na brzegu, otrzymano 'ala@.com'"),
        ("ala@example.", ValueError, "email: domena musi zawierać kropkę, ale nie na brzegu, otrzymano 'ala@example.'"),
    ],
)
def test_validate_email_errors(value, error, expected_message):
    check_error(validate_email, value, error, expected_message)


@pytest.mark.parametrize(("value", "expected"), [(13, 13), (120, 120), (42, 42), ("42", 42), (" 18 ", 18)])
def test_validate_age(value, expected):
    result = validate_age(value)
    assert result == expected, f"validate_age({value!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    assert type(result) is int, (
        f"validate_age({value!r}) powinno zwrócić int, a zwróciło {type(result).__name__}"
    )


@pytest.mark.parametrize(
    ("value", "error", "expected_message"),
    [
        (True, TypeError, "age: oczekiwano liczby całkowitej, otrzymano bool"),
        (42.0, TypeError, "age: oczekiwano liczby całkowitej, otrzymano float"),
        (None, TypeError, "age: oczekiwano liczby całkowitej, otrzymano NoneType"),
        ("abc", ValueError, "age: oczekiwano liczby całkowitej, otrzymano 'abc'"),
        ("", ValueError, "age: oczekiwano liczby całkowitej, otrzymano ''"),
        ("4.5", ValueError, "age: oczekiwano liczby całkowitej, otrzymano '4.5'"),
        (12, ValueError, "age: musi być w zakresie od 13 do 120, otrzymano 12"),
        (121, ValueError, "age: musi być w zakresie od 13 do 120, otrzymano 121"),
        (-3, ValueError, "age: musi być w zakresie od 13 do 120, otrzymano -3"),
        ("7", ValueError, "age: musi być w zakresie od 13 do 120, otrzymano 7"),  # napis zamieniony na liczbę
        ("-3", ValueError, "age: musi być w zakresie od 13 do 120, otrzymano -3"),
    ],
)
def test_validate_age_errors(value, error, expected_message):
    check_error(validate_age, value, error, expected_message)


def test_validate_age_keeps_cause():
    with pytest.raises(ValueError) as exc_info:
        validate_age("abc")
    cause = exc_info.value.__cause__
    assert isinstance(cause, ValueError), (
        f"__cause__ błędu z validate_age('abc') powinno zwrócić ValueError z int(), a zwróciło {cause!r}"
    )


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        (
            {"username": " Ala_Kot ", "email": "ALA@EXAMPLE.COM", "age": "42"},
            {"username": "ala_kot", "email": "ala@example.com", "age": 42},
        ),
        ({"age": 30, "username": "ola", "email": "ola@x.pl"}, {"username": "ola", "email": "ola@x.pl", "age": 30}),
    ],
)
def test_validate_registration(data, expected):
    original = dict(data)
    result = validate_registration(data)
    assert result == expected, (
        f"validate_registration({original!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )
    assert data == original, f"data po validate_registration(data) powinno zwrócić {original!r}, a zwróciło {data!r}"


@pytest.mark.parametrize(
    ("data", "expected_message"),
    [
        (
            {"username": "x", "email": "zly", "age": 7},
            "username: długość musi wynosić od 3 do 20 znaków, otrzymano 1; "
            "email: oczekiwano adresu w postaci nazwa@domena, otrzymano 'zly'; "
            "age: musi być w zakresie od 13 do 120, otrzymano 7",
        ),
        ({}, "username: pole jest wymagane; email: pole jest wymagane; age: pole jest wymagane"),
        ({"email": "ala@example.com"}, "username: pole jest wymagane; age: pole jest wymagane"),
        ({"username": "ala", "email": "ala@example.com", "age": 20, "admin": True}, "admin: nieznane pole"),
        ({"username": 123, "email": "ala@example.com", "age": 20}, "username: oczekiwano napisu, otrzymano int"),
        (
            {"username": "ala", "email": None, "age": True, "role": "x", "admin": 1},
            "email: oczekiwano napisu, otrzymano NoneType; age: oczekiwano liczby całkowitej, otrzymano bool; "
            "role: nieznane pole; admin: nieznane pole",
        ),
    ],
    ids=["three-bad-values", "empty-form", "two-missing", "unknown-field", "wrong-type", "mixed"],
)
def test_validate_registration_collects_all_errors(data, expected_message):
    check_error(validate_registration, data, ValidationError, expected_message)


def test_validation_error_is_value_error():
    result = issubclass(ValidationError, ValueError)
    assert result == True, f"issubclass(ValidationError, ValueError) powinno zwrócić True, a zwróciło {result!r}"  # noqa: E712


@pytest.mark.parametrize("data", [None, [("username", "ala")], "ala"])
def test_validate_registration_rejects_non_dict(data):
    # Zły typ całego formularza to błąd programisty — zwykły TypeError, nie ValidationError.
    with pytest.raises(TypeError, match="^data: oczekiwano słownika"):
        validate_registration(data)
