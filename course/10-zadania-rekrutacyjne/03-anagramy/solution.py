# Rozwiązanie wzorcowe — anagramy.
# Podpis słowa o długości k to jego posortowane litery: O(k log k). Stąd is_anagram działa
# w O(k log k), a group_anagrams w O(n · k log k) dla n słów — każde słowo sortujemy raz,
# a grupę w słowniku znajdujemy średnio w O(1).


def _signature(text):
    """Podpis anagramu: małe litery bez spacji, posortowane — wspólny dla całej grupy."""
    return "".join(sorted(text.lower().replace(" ", "")))


def is_anagram(first, second):
    """Zwraca True, jeśli napisy są anagramami (bez spacji i bez rozróżniania wielkości liter)."""
    if not isinstance(first, str) or not isinstance(second, str):
        raise TypeError("oba argumenty muszą być napisami")
    return _signature(first) == _signature(second)


def group_anagrams(words):
    """Dzieli listę słów na grupy anagramów w kolejności pierwszego wystąpienia."""
    if not isinstance(words, list):
        raise TypeError(f"words musi być listą, a jest typu {type(words).__name__}")
    groups = {}  # podpis -> słowa z tej grupy; dict pamięta kolejność wstawiania kluczy
    for word in words:
        if not isinstance(word, str):
            raise TypeError(f"każde słowo musi być napisem, a {word!r} jest typu {type(word).__name__}")
        groups.setdefault(_signature(word), []).append(word)
    return list(groups.values())
