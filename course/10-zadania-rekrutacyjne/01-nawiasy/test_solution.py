import pytest

from solution import first_error_index, is_balanced

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(("text", "expected"), [("(a[b]{c})", True), ("([)]", False), ("((", False), (")(", False)])
def test_example_is_balanced(text, expected):
    result = is_balanced(text)
    assert result is expected, f"is_balanced({text!r}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.public
@pytest.mark.parametrize(("text", "expected"), [("(]", 1), ("a)", 1), ("x(()", 1)])
def test_example_first_error_index(text, expected):
    result = first_error_index(text)
    assert result == expected, f"first_error_index({text!r}) powinno zwrócić {expected}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "text",
    ["", "abc", "()", "([]{})", "(a[b]{c})", "{[()()]}", "def f(x): return [x, {1: 2}]"],
)
def test_is_balanced_accepts_correct_text(text):
    assert is_balanced(text) is True, f"{text!r} ma poprawne nawiasy"


@pytest.mark.parametrize("text", ["(", ")", "([)]", "((", ")(", "(]", "{[}", "(()))"])
def test_is_balanced_rejects_incorrect_text(text):
    assert is_balanced(text) is False, f"{text!r} ma niepoprawne nawiasy"


@pytest.mark.parametrize("text", [None, 123, ["(", ")"]])
def test_is_balanced_rejects_non_text(text):
    with pytest.raises(TypeError):
        is_balanced(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", -1),
        ("(a[b]{c})", -1),
        ("(]", 1),  # zły nawias zamykający
        ("a)", 1),  # zamknięcie bez otwarcia
        (")(", 0),
        ("([)]", 2),
        ("{[()]}}", 6),  # nadmiarowe zamknięcie na końcu
        ("x(()", 1),  # niezamknięty nawias pod indeksem 1
        ("(()", 0),  # najwcześniejszy niezamknięty, a nie ostatni
        ("ab(cd[ef]gh", 2),
    ],
)
def test_first_error_index(text, expected):
    result = first_error_index(text)
    assert result == expected, f"first_error_index({text!r}) powinno zwrócić {expected}, a zwróciło {result!r}"


def test_first_error_index_rejects_non_text():
    with pytest.raises(TypeError):
        first_error_index(None)
