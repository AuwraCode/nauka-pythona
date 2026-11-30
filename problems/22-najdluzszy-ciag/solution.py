# Najdłuższy ciąg kolejnych liczb — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i pamięci — każdą liczbę pętla while odwiedza najwyżej raz.


def longest_consecutive(numbers):
    """Zwraca długość najdłuższego ciągu kolejnych liczb całkowitych, jaki da się ułożyć."""
    present = set(numbers)  # bez powtórzeń i z szybkim pytaniem „czy ta liczba jest?”
    best = 0
    for number in present:
        # Liczymy tylko od początku ciągu — gdy number - 1 nie ma w zbiorze.
        # Dzięki temu każdy ciąg przechodzimy raz, a nie od każdego jego elementu.
        if number - 1 in present:
            continue
        length = 1
        while number + length in present:
            length += 1
        best = max(best, length)
    return best
