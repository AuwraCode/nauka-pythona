# Rozwiązanie wzorcowe — dwie liczby o zadanej sumie.
# Obie funkcje przechodzą listę raz, a słownik odpowiada średnio w O(1),
# więc działają w czasie O(n) i pamięci O(n).

from collections import Counter


def _validate(numbers, target):
    if not isinstance(numbers, list):
        raise TypeError(f"numbers musi być listą, a jest typu {type(numbers).__name__}")
    if not isinstance(target, int):
        raise TypeError(f"target musi być liczbą całkowitą, a jest typu {type(target).__name__}")
    for number in numbers:
        if not isinstance(number, int):
            raise TypeError(f"elementy listy muszą być liczbami całkowitymi, a {number!r} nie jest")


def two_sum(numbers, target):
    """Zwraca (i, j), i < j, dla których numbers[i] + numbers[j] == target, albo None."""
    _validate(numbers, target)
    first_index = {}  # wartość -> indeks jej PIERWSZEGO wystąpienia (daje najmniejsze i)
    for j, number in enumerate(numbers):
        i = first_index.get(target - number)
        if i is not None:  # nie `if i:` — indeks 0 też jest poprawny
            return (i, j)  # idziemy po j rosnąco, więc pierwsza znaleziona para ma najmniejsze j
        first_index.setdefault(number, j)  # setdefault nie nadpisze wcześniejszego indeksu
    return None


def count_pairs(numbers, target):
    """Zwraca liczbę par indeksów i < j, dla których numbers[i] + numbers[j] == target."""
    _validate(numbers, target)
    seen = Counter()  # ile razy każda wartość wystąpiła przed bieżącym indeksem
    pairs = 0
    for number in numbers:
        pairs += seen[target - number]  # każde wcześniejsze dopełnienie tworzy parę z bieżącym
        seen[number] += 1
    return pairs
