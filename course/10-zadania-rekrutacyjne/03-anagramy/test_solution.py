from itertools import permutations

import pytest

from solution import group_anagrams, is_anagram

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


@pytest.mark.public
@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ("kot", "tok", True),
        ("Ryba", "BARY", True),
        ("Dormitory", "dirty room", True),
        ("kot", "kat", False),
        ("kot", "koty", False),
    ],
)
def test_example_is_anagram(first, second, expected):
    result = is_anagram(first, second)
    assert result == expected, f"is_anagram({first!r}, {second!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_group_anagrams():
    words = ["kot", "kos", "tok", "lis", "sok", "kto"]
    expected = [["kot", "tok", "kto"], ["kos", "sok"], ["lis"]]
    result = group_anagrams(words)
    assert result == expected, f"group_anagrams({words!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ("aab", "abb", False),  # te same litery, ale inne ilości
        ("abc", "abcd", False),
        ("", "", True),
        ("kot", "kot", True),  # napis jest anagramem samego siebie
        ("a b", "ab", True),  # spacje pomijamy
        ("kot", "tok ", True),
        ("a,b", "b,a", True),  # przecinek to zwykły znak
        ("a,b", "ab", False),
        ("Żółw", "WÓŁŻ", True),  # polskie litery i wielkość liter
    ],
)
def test_is_anagram(first, second, expected):
    result = is_anagram(first, second)
    assert result == expected, f"is_anagram({first!r}, {second!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(("first", "second"), [(None, "kot"), ("kot", None), (123, "123"), (["k", "o", "t"], "kot")])
def test_is_anagram_rejects_non_text(first, second):
    with pytest.raises(TypeError):
        is_anagram(first, second)


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ([], []),
        (["kot"], [["kot"]]),
        (["Kot", "tok", "KTO"], [["Kot", "tok", "KTO"]]),  # wielkość liter bez znaczenia, pisownia bez zmian
        (["kot", "kot", "tok"], [["kot", "kot", "tok"]]),  # powtórzenia zostają
        (["ab", "cd", "ba", "dc", "ab"], [["ab", "ba", "ab"], ["cd", "dc"]]),
        (["ab", "abb", "bab", "a"], [["ab"], ["abb", "bab"], ["a"]]),  # różne długości to różne grupy
        (["Dormitory", "room", "dirty room"], [["Dormitory", "dirty room"], ["room"]]),
        (["", "a", ""], [["", ""], ["a"]]),
    ],
)
def test_group_anagrams(words, expected):
    result = group_anagrams(words)
    assert result == expected, f"group_anagrams({words!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_group_anagrams_many_words():
    first = ["".join(p) for p in permutations("abcde")]  # 120 anagramów „abcde”
    second = ["".join(p) for p in permutations("vwxyz")]  # 120 anagramów „vwxyz”
    words = [word for pair in zip(first, second) for word in pair]  # na przemian
    expected = [first, second]
    result = group_anagrams(words)
    assert result == expected, (
        f"group_anagrams(<240 słów na przemian z dwóch grup>) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize("words", [None, "kot", ["kot", 5], ["kot", None]])
def test_group_anagrams_rejects_wrong_types(words):
    with pytest.raises(TypeError):
        group_anagrams(words)
