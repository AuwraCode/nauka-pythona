# Wszystkie podzbiory — rozwiązanie wzorcowe.
# Złożoność: O(2^n · n) czasu i pamięci — tyle elementów mają razem wszystkie podzbiory.


def subsets(items):
    """Zwraca listę wszystkich podzbiorów items: od najkrótszych, w kolejności pozycji."""
    n = len(items)
    # Podzbiór opisujemy rosnącą listą pozycji (indeksów) w items.
    # level to wszystkie podzbiory bieżącej długości — już w wymaganej kolejności.
    level = [[]]
    result = [[]]
    for _ in range(n):
        next_level = []
        for positions in level:
            # Dokładamy tylko pozycje większe od ostatniej: każdy podzbiór powstaje raz,
            # a rozszerzenia wcześniejszego podzbioru trafiają na listę wcześniej.
            first_free = positions[-1] + 1 if positions else 0
            for position in range(first_free, n):
                next_level.append(positions + [position])
        # Pozycje zamieniamy na elementy — powtórzenia w items to po prostu różne pozycje.
        for positions in next_level:
            result.append([items[position] for position in positions])
        level = next_level
    return result
