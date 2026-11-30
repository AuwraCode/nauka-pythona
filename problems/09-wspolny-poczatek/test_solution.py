import pytest

from solution import common_prefix


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        (["przystanek", "przystań", "przysmak"], "przys"),
        (["interes", "internet", "intercyza"], "inter"),
        (["dom", "domek", "domowy"], "dom"),  # całe pierwsze słowo
        (["kot", "kotlet", "kotwica"], "kot"),
        (["abcd", "ab", "abc"], "ab"),  # najkrótsze słowo nie stoi na początku listy
        (["alarm", "ala", "alarm"], "ala"),
        (["las", "las", "las"], "las"),  # powtórzone słowa
        (["sok", "kos"], ""),  # różne już pierwsze znaki
        (["mama", "tata"], ""),
        (["Kot", "kot"], ""),  # wielkość liter ma znaczenie
        (["Kraków", "Krasnystaw", "Kraśnik"], "Kra"),  # wielka litera zostaje w wyniku
        (["", "abc"], ""),  # pusty napis na liście
        (["samotność"], "samotność"),  # jedno słowo
        (["a"], "a"),
        ([], ""),  # pusta lista
    ],
)
def test_common_prefix(words, expected):
    call = f"common_prefix({words!r})"
    result = common_prefix(words)
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"
