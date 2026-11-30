# Rozwiązanie wzorcowe — sortowanie i parametr key.


def median(numbers):
    """Zwraca medianę listy liczb."""
    if not isinstance(numbers, list):
        raise TypeError(f"numbers musi być listą, a jest typu {type(numbers).__name__}")
    if not numbers:
        raise ValueError("mediana pustej listy nie istnieje")
    ordered = sorted(numbers)  # sorted() zwraca nową listę; numbers.sort() zmieniłoby argument
    middle = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[middle]  # nieparzysta liczba elementów: dokładnie jeden środkowy
    return (ordered[middle - 1] + ordered[middle]) / 2  # parzysta: średnia dwóch środkowych


def word_key(word):
    """Klucz sortowania: najpierw długość, potem słowo małymi literami."""
    return (len(word), word.lower())


def sort_words(words):
    """Zwraca nową listę słów: od najkrótszego, przy równej długości alfabetycznie bez względu na wielkość liter."""
    if not isinstance(words, list):
        raise TypeError(f"words musi być listą, a jest typu {type(words).__name__}")
    # Sortowanie jest stabilne: "Ala" i "ala" mają ten sam klucz, więc zostają w kolejności wejściowej.
    return sorted(words, key=word_key)


def leaderboard_key(player):
    """Klucz sortowania graczy: punkty malejąco (minus odwraca kolejność), imię rosnąco."""
    return (-player[1], player[0])


def leaderboard(players):
    """Zwraca imiona graczy od najlepszego wyniku; przy remisie alfabetycznie."""
    if not isinstance(players, list):
        raise TypeError(f"players musi być listą, a jest typu {type(players).__name__}")
    for player in players:
        if not isinstance(player[1], (int, float)):
            raise TypeError(f"punkty gracza {player[0]!r} muszą być liczbą")
    names = []
    for player in sorted(players, key=leaderboard_key):  # sorted() nie rusza listy players
        names.append(player[0])
    return names
