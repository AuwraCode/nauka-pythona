# Słowa w odwrotnej kolejności — rozwiązanie wzorcowe.
# Złożoność: O(n) czasu i O(n) pamięci, gdzie n to długość napisu.


def reverse_words(text):
    """Zwraca słowa z text w odwrotnej kolejności, rozdzielone pojedynczymi spacjami."""
    # split() bez argumentu tnie po dowolnej liczbie spacji i pomija puste kawałki,
    # więc spacje na brzegach i wielokrotne spacje znikają same.
    words = text.split()
    # Słowa od ostatniego do pierwszego. range kończy się przed wartością stop,
    # więc stop = -1, żeby objąć indeks 0. (Krócej: words[::-1] — wycinek z krokiem -1
    # odwraca listę tak samo jak napis).
    backwards = []
    for i in range(len(words) - 1, -1, -1):
        backwards.append(words[i])
    # Pusty napis albo same spacje dają pustą listę słów, a " ".join([]) to "".
    return " ".join(backwards)
