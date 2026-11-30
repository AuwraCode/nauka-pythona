# Wspólny początek — rozwiązanie wzorcowe.
# Złożoność: O(S) czasu, gdzie S to łączna liczba znaków wszystkich słów; O(1) dodatkowej pamięci.


def common_prefix(words):
    """Zwraca najdłuższy wspólny początek wszystkich słów z listy."""
    if not words:
        return ""  # pusta lista — nie ma czego porównywać
    first = words[0]
    # Wspólny początek nie jest dłuższy od pierwszego słowa, więc sprawdzamy jego znaki
    # kolumnami: znak 0 we wszystkich słowach, potem znak 1 i tak dalej.
    for i in range(len(first)):
        for word in words:
            # Słowo się skończyło albo ma tu inny znak — wspólny początek to first[:i].
            if i >= len(word) or word[i] != first[i]:
                return first[:i]
    # Całe pierwsze słowo jest początkiem wszystkich (także gdy na liście jest jedno słowo).
    return first
