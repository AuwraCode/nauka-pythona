# Sortowanie i parametr key — uzupełnij funkcje oznaczone TODO.
# Funkcje pomocnicze dla parametru key (np. word_key) możesz dopisać obok — nazwij je, jak chcesz.


def median(numbers):
    """Zwraca medianę listy liczb: median([3, 1, 2]) -> 2, median([4, 1, 3, 2]) -> 2.5.

    Lista wejściowa ma zostać bez zmian.
    ValueError dla pustej listy, TypeError, jeśli numbers nie jest listą.
    """
    # TODO: posortuj KOPIĘ listy i znajdź środek
    pass


def sort_words(words):
    """Zwraca nową listę słów od najkrótszego; przy równej długości alfabetycznie bez względu na wielkość liter.

    sort_words(["pies", "Kot", "ara", "mysz"]) -> ["ara", "Kot", "mysz", "pies"]
    TypeError, jeśli words nie jest listą.
    """
    # TODO: sorted(words, key=...) z funkcją, która zwraca dwa kryteria naraz
    pass


def leaderboard(players):
    """Zwraca imiona graczy od najwyższego wyniku; przy remisie alfabetycznie.

    leaderboard([["Ola", 50], ["Adam", 70], ["Ewa", 50]]) -> ["Adam", "Ewa", "Ola"]
    TypeError, jeśli players nie jest listą albo czyjeś punkty nie są liczbą.
    """
    # TODO
    pass
